# -*- coding: utf-8 -*-
"""
Ecosystem backed with json-formatted text files, basically a key-value store where the
key is part of the file name, so it's easy to retrieve.
"""
import base64
import json
import logging
import re
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import Optional, Dict
from urllib.parse import urljoin

from fastapi import FastAPI, Response, Request, HTTPException, Query
from pydantic import BaseModel, Field
from starlette.responses import RedirectResponse

from data_models import TraceabilityLink, TraceabilityRecord, FetchRecordsResponse, EventTypeMapping, \
    RecordLocationPair

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"

DATA_DIR = Path("./data/text-file-based")
DATA_DIR.mkdir(exist_ok=True, parents=True)

app = FastAPI(
    title="NIST Traceability Ecosystem, Text File-Based",
    description="""A very streamlined example of a traceability ecosystem backend.""",
    version="0.1.0",
)


# ########################
# E N D P O I N T S
#

@app.get("/")
async def root():
    """Redirects to /docs"""
    return RedirectResponse(url='/docs')


@app.get("/info")
async def info(request: Request) -> Dict:
    """Return some basic info about this ecosystem.
    This can help if you're firing up a lot of backends."""
    meta = load_record_count_meta()
    response = {
        "description": "A text file-backed ecosystem",
        "baseUrl": str(request.base_url),
        # "ZrecordCounts": {_evt: len(_hashes) for _evt, _hashes in meta.hashes_by_event_type.items()},
        "recordCounts": meta,
    }

    return response


@app.get("/records/fetch")
async def records_fetch_query(hash_value: str = Query(alias="hash")) -> Optional[TraceabilityRecord]:
    """
    Returns a single TraceabilityRecord based on its hash value.

    A hash value does not need to be the identifying marker by which a record is retrieved,
    but it is a very natural and convenient one, so that's what we have chosen here.

    Handles the case with query parameter, eg, /records/fetch?hash=ABCDEFGHEXVALUEHASH.
    We have to do these shenanigans because 'hash' is a Python built-in word, and causes
    problems if we use it as a variable name, yet we want 'hash' to be the query parameter key."""
    return await records_fetch_path(hash_value)


@app.get("/records/fetch/{hash_value}")
async def records_fetch_path(hash_value: str) -> Optional[TraceabilityRecord]:
    """Retrieves the permanent record for a TraceabilityRecord object.
    Links to this endpoint are the Traceability Links that show
    up in records such as AssembleRecord or ShipRecord.
    If the record does not exist, this will raise a 404 error.
    The endpoint can be /records/fetch/ABCDEFGHEXVALUEHASH or
    /records/fetch?hash=ABCDEFGHEXVALUEHASH.
    """
    # 2F817BCD3A85FD8A0EB086D7D93F88CE672DC34338A3E0E7DCD73A1CAE2661D7
    perm_bytes = read_record_file(hash_value)
    retrieved_hash = sha256(perm_bytes).digest().hex().upper()

    # If hashes do not match, return an HTTP 500 error with some information
    if hash_value.upper() != retrieved_hash.upper():
        try:
            json_model = json.loads(perm_bytes.decode())
            json_error = None
        except json.JSONDecodeError as ex:
            json_error = str(ex)
            json_model = None
        error_msg = {
            "error": "The hash value does not match the hash value of the data retrieved",
            "invalidRecord": {
                "rawInvalidRecordJson": json_model,
                "providedHash": hash_value,
                "retrievedHash": retrieved_hash,
                "jsonError": json_error,
                "rawInvalidRecordText": perm_bytes.decode("utf-8"),
                "rawInvalidRecordB64": base64.b64encode(perm_bytes).decode("ascii"),
            }
        }
        raise HTTPException(status_code=500, detail=error_msg)

    return Response(content=perm_bytes, media_type="application/json")


@app.post("/records/create")
async def records_create(request: Request, record: TraceabilityRecord) -> TraceabilityLink:
    """
    Creates a new TraceabilityRecord object that is posted to it and returns a
    TraceabilityLink object in response.
    """
    # Step 1: Set up permanent data and hash
    perm_json_string = record.model_dump_json(indent=2)
    perm_bytes = perm_json_string.encode('utf-8')
    perm_hash = sha256(perm_bytes).digest().hex().upper()

    # Step 2: Write to file
    file_raw = new_path_from_hash(hash=perm_hash, event_type=record.event_type).resolve()
    try:
        with open(file_raw, "wb") as f:
            f.write(perm_bytes)
    except Exception as ex:
        raise HTTPException(500, detail=f"Could not save data: {type(ex)} {str(ex)}")
    #
    # # Step 3: Update metadata
    # meta = load_metadata()
    # if record.event_type not in meta.hashes_by_event_type:
    #     meta.hashes_by_event_type[record.event_type] = []
    # meta.hashes_by_event_type[record.event_type].append(perm_hash)
    # save_metadata(meta)

    # Step 4: Create traceability link
    link = create_traceability_link(request=request, hash=perm_hash)
    return link


@app.get("/records/fetch-all")
async def records_fetch_all_query(request: Request, event_type: str = Query(alias="type")) -> FetchRecordsResponse:
    """ """
    return await records_fetch_all_path(request=request, event_type=event_type)


@app.get("/records/fetch-all/{event_type}")
async def records_fetch_all_path(request: Request, event_type: str = None) -> FetchRecordsResponse:
    """PROBABLY NOT FOR PRODUCTION.
    Returns all records of all types or just the requested type.
    This is helpful during development, but in production the idea is that a query
    cannot just return all records.
    Possibly a layer of features could be added to view an organization's own records, but
    that is not addressed here.
    """
    # Step 1: If the type 'all' is used, then include all the types
    if not event_type or event_type.lower() == "all":
        event_type = ",".join(EventTypeMapping.keys())

    # Step 2: If there is a comma-separated list of types, fetch each one
    if "," in event_type:
        master_response = FetchRecordsResponse()
        for _evt in event_type.split(","):
            resp: FetchRecordsResponse = await records_fetch_all_path(request=request, event_type=_evt)
            master_response.rec_loc_pairs += resp.rec_loc_pairs
            master_response.errors += resp.errors
        return master_response

    else:
        # Step 3: This is where we fetch a single event type
        response = FetchRecordsResponse()
        event_type = event_type.strip()
        meta = load_record_count_meta()
        hashes = meta.hashes_by_event_type.get(event_type, [])
        for hash in hashes:
            _rec_bytes = read_record_file(hash)
            _rec = TraceabilityRecord.validate_based_on_event_type(_rec_bytes.decode())

            # Recreate the traceability link based on the hash
            _link = create_traceability_link(request=request, hash=hash)

            _pair = RecordLocationPair(record=_rec, link=_link)
            response.rec_loc_pairs.append(_pair)
        return response


# ########################
# S U P P O R T
#

def create_traceability_link(request: Request, hash: str) -> TraceabilityLink:
    """Creates a permanent link based on the base URL for the endpoint calling it."""
    absolute_url = urljoin(str(request.base_url), app.url_path_for("records_fetch_path", hash_value=hash))
    return TraceabilityLink(
        resource_link=absolute_url,
        resource_hash=hash
    )


def new_path_from_hash(hash: str, event_type: str = None) -> Path:
    """Returns a file pathname based on the hash provided."""

    if not DATA_DIR.exists() and DATA_DIR.is_dir():
        DATA_DIR.mkdir(exist_ok=True, parents=True)
    candidate_file = DATA_DIR.joinpath(f"permanent_data-{event_type}-{hash}.json").resolve()
    if not candidate_file.is_relative_to(DATA_DIR.resolve()):
        raise RuntimeWarning(f"Hash and Event Type created suspicious filename "
                             f"outside data directory: {candidate_file}")
    return candidate_file


def find_path_from_hash(hash: str) -> Path:
    """When looking up a file based on a hash, search the data directory for the correctly-named
    file, regardless of the event_type that is embedded in the file."""

    if not DATA_DIR.exists() and DATA_DIR.is_dir():
        DATA_DIR.mkdir(exist_ok=True, parents=True)
    candidate_files = list(DATA_DIR.glob(f"permanent_data-*-{hash}.json"))
    if len(candidate_files) == 1:
        return candidate_files[0].resolve()


def read_record_file(hash) -> Optional[bytes]:
    candidate_file_raw = find_path_from_hash(hash)

    if not candidate_file_raw:
        raise HTTPException(status_code=404, detail=f"Record not found for hash={hash}")

    # Step 1: Make sure file is not outside base directory
    logger.debug(f"Examing file {candidate_file_raw}")
    if not candidate_file_raw.is_relative_to(DATA_DIR.resolve()):
        logger.warning(f"The hash value {hash} resulted in a filename outside the base directory.\n"
                       f"Base directory: {DATA_DIR.resolve()}\n"
                       f"Candidate file: {candidate_file_raw}")
        raise HTTPException(status_code=404,
                            detail=f"Refusing suspicious hash value, which resulted in bad filename: {hash}")

    # Step 2: Read the file
    try:
        with open(candidate_file_raw, "rb") as f:
            perm_bytes = f.read()
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Data for hash={hash} not found")
    except Exception as ex:
        raise HTTPException(status_code=404, detail=f"{type(ex)} {str(ex)}")

    return perm_bytes


class RecordCountMeta(BaseModel):
    count_by_event_type: Dict[str, int] = Field(default=dict)


def load_record_count_meta() -> Dict[str, int]:
    meta = {}
    grouping = defaultdict(list)
    for file in DATA_DIR.glob("permanent_data-*.json"):
        m = re.match(r"permanent_data-(\w+)-(\w+).json", file.name)
        if m:
            _event_type = m.group(1)
            _hash = m.group(2)
            grouping[_event_type].append(_hash)

    meta = {_evt: len(_hashes) for _evt, _hashes in grouping.items()}

    return meta
