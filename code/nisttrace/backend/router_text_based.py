# -*- coding: utf-8 -*-
"""
Ecosystem backed with json-formatted text files, basically a key-value store where the
key is part of the file name, so it's easy to retrieve.

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import base64
import json
import logging
import re
from collections import defaultdict
from hashlib import sha256
from os import PathLike
from pathlib import Path
from typing import Optional, Dict, List, Annotated, Union, Any
from urllib.parse import urljoin

import yaml
from fastapi import Response, Request, HTTPException, Query, APIRouter
from starlette.responses import RedirectResponse

from nisttrace.backend.app import BackendRouter
from nisttrace.data_models import TraceabilityLink, TraceabilityRecord, EventTypeMapping, \
    RecordLocationPair, ShipRecord, RecordTypes

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


class TextRouter(BackendRouter):
    def __init__(self, ):
        super().__init__()
        self.config_dir: Path = Path()
        self.config_data: Dict = {}

    def configure(self, config_dir: Path) -> "TextRouter":
        self.config_dir: Path = Path(config_dir) if config_dir is not None else Path()
        config_file = self.config_dir / "ecoconfig.yml"
        with open(config_file, "r") as f:
            self.config_data = yaml.safe_load(f)
        logger.info(f"Using data directory: {self.data_dir}")

    @property
    def data_dir(self) -> Path:
        data_dir_val = self.config_data.get("dataDir")
        data_dir = Path(data_dir_val) if data_dir_val is not None else Path()
        if not data_dir.is_absolute():
            data_dir = self.config_dir / data_dir
        if data_dir.exists() and not data_dir.is_dir():
            raise RuntimeWarning(f"The data directory {data_dir} exists but is not a directory.")
        elif not data_dir.exists():
            data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir


router = TextRouter()


# ########################
# E N D P O I N T S
#

@router.get("/")
def root():
    """Redirects to /docs"""
    return RedirectResponse(url='/docs')


@router.get("/info")
def info(request: Request) -> Dict:
    """Return some basic info about this ecosystem.
    This can help if you're firing up a lot of backends."""
    meta = load_record_count_meta()
    response = {
        "title": router.config_data.get("name"),
        "description": router.config_data.get("description"),
        "baseUrl": str(request.base_url),
        "recordCounts": meta,
    }


    return response


@router.get("/records/fetch")
def records_fetch_query(hash_value: str = Query(alias="hash")) -> Optional[TraceabilityRecord]:
    """
    Returns a single TraceabilityRecord based on its hash value.

    A hash value does not need to be the identifying marker by which a record is retrieved,
    but it is a very natural and convenient one, so that's what we have chosen here.

    Handles the case with query parameter, eg, /records/fetch?hash=ABCDEFGHEXVALUEHASH.
    We have to do these shenanigans because 'hash' is a Python built-in word, and causes
    problems if we use it as a variable name, yet we want 'hash' to be the query parameter key."""
    return records_fetch_path(hash_value)


@router.get("/records/fetch/{hash_value}")
def records_fetch_path(hash_value: str) -> Optional[TraceabilityRecord]:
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


@router.post("/records/create")
def records_create(request: Request, record: RecordTypes) -> TraceabilityLink:
    """
    Creates a new TraceabilityRecord object that is posted to it and returns a
    TraceabilityLink object in response.


    Note, the Type Hinting is important here. If we just have the super class TraceabilityRecord
    then FastAPI ignores the subclass fields. Weird.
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


@router.get("/records/fetch-all")
def records_fetch_all_query(request: Request,
                            event_types: Annotated[str, Query(alias="types")] = None
                            ) -> List[RecordLocationPair]:
    """ """
    return records_fetch_all_path(request=request, event_types=event_types)


@router.get("/records/fetch-all/{event_types}")
def records_fetch_all_path(request: Request, event_types: str = None) -> List[RecordLocationPair]:
    """PROBABLY NOT FOR PRODUCTION.
    Returns all records of all types or just the requested types (comma-separated list).
    This is helpful during development, but in production the idea is that a query
    cannot just return all records.
    Possibly a layer of features could be added to view an organization's own records, but
    that is not addressed here.
    """
    # Step 1: If the type 'all' is used, then include all the types
    if not event_types or event_types.lower() == "all":
        event_types = ",".join(EventTypeMapping.keys())

    # Step 2: Make a list of event types, even if a list of one
    event_types = [e.strip() for e in event_types.split(",")]
    response: List[RecordLocationPair] = list()
    hashes_by_type = load_record_hashes()
    for _type in event_types:
        for _hash in hashes_by_type.get(_type, []):
            _rec_bytes = read_record_file(_hash)
            _rec = TraceabilityRecord.validate_based_on_event_type(_rec_bytes.decode())

            # Recreate the traceability link based on the hash
            _link = create_traceability_link(request=request, hash=_hash)

            response.append(RecordLocationPair(record=_rec, link=_link))
    return response


# ########################
# S U P P O R T
#

def create_traceability_link(request: Request, hash: str) -> TraceabilityLink:
    """Creates a permanent link based on the base URL for the endpoint calling it."""
    absolute_url = urljoin(str(request.base_url), router.url_path_for("records_fetch_path", hash_value=hash))
    return TraceabilityLink(
        resource_link=absolute_url,
        resource_hash=hash
    )


def new_path_from_hash(hash: str, event_type: str = None) -> Path:
    """Returns a file pathname based on the hash provided."""

    candidate_file = router.data_dir.joinpath(f"permanent_data-{event_type}-{hash}.json").resolve()
    if not candidate_file.is_relative_to(router.data_dir.resolve()):
        raise RuntimeWarning(f"Hash and Event Type created suspicious filename "
                             f"outside data directory: {candidate_file}")
    return candidate_file


def find_path_from_hash(hash: str) -> Path:
    """When looking up a file based on a hash, search the data directory for the correctly-named
    file, regardless of the event_type that is embedded in the file."""

    candidate_files = list(router.data_dir.glob(f"permanent_data-*-{hash}.json"))
    if len(candidate_files) == 1:
        return candidate_files[0].resolve()


def read_record_file(hash) -> Optional[bytes]:
    candidate_file_raw = find_path_from_hash(hash)

    if not candidate_file_raw:
        raise HTTPException(status_code=404, detail=f"Record not found for hash={hash}")

    # Step 1: Make sure file is not outside base directory
    logger.debug(f"Examing file {candidate_file_raw}")
    if not candidate_file_raw.is_relative_to(router.data_dir.resolve()):
        logger.warning(f"The hash value {hash} resulted in a filename outside the base directory.\n"
                       f"Base directory: {router.data_dir.resolve()}\n"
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


def load_record_hashes() -> Dict[str, List[str]]:
    """Returns references to all records, grouped by event type.
    This is probably not something you would have in a production system,
    but it is handy for development."""
    grouping: Dict[str, List[str]] = defaultdict(list)
    for file in router.data_dir.glob("permanent_data-*.json"):
        m = re.match(r"permanent_data-(\w+)-(\w+).json", file.name)
        if m:
            _event_type = m.group(1)
            _hash = m.group(2)
            grouping[_event_type].append(_hash)

    return grouping


def load_record_count_meta() -> Dict[str, int]:
    """Returns how many records there are of each event type"""
    return {_evt: len(_hashes) for _evt, _hashes in load_record_hashes().items()}
