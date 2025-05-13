# -*- coding: utf-8 -*-
"""
Ecosystem backed by a CouchDB database.
"""
import base64
import json
import logging
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from typing import Optional, Dict, Annotated
from urllib.parse import urljoin

import couchdb
import toml
from fastapi import FastAPI, Response, Request, HTTPException, Query
from pydantic import BaseModel, Field
from starlette.responses import RedirectResponse

from data_models import TraceabilityLink, TraceabilityRecord, FetchRecordsResponse, EventTypeMapping, \
    RecordLocationPair

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"

app = FastAPI(
    title="NIST Traceability Ecosystem, CouchDB-Based",
    description="""A very streamlined example of a traceability ecosystem backend.""",
    version="0.1.0",
)


class CouchRecord(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    event_type: Optional[str] = Field(title="Event type", default=None)
    permanent_b64_bytes: Optional[str] = Field(title="Permanent bytes", default=None)
    permanent_hash: Optional[str] = Field(title="Permanent hash", default=None)


def config() -> Dict:
    config = toml.loads(Path(__file__).parent.joinpath(Path("couchdb_config_actual.toml")).read_text(encoding="utf-8"))
    return config


@contextmanager
def db_connect() -> couchdb.Database:
    username = config().get("couchdb", {}).get("username")
    password = config().get("couchdb", {}).get("password")
    hostname = config().get("couchdb", {}).get("hostname", "localhost")
    port = config().get("couchdb", {}).get("port", 5984)
    couch = couchdb.Server(f"http://{username}:{password}@{hostname}:{port}")
    if "ecosystem" not in couch:
        # logger.info(f"Creating database called 'ecosystem' in CouchDB...")
        db = couch.create("ecosystem")
    else:
        # logger.info(f"Retrieving existing database called 'ecosystem' in CouchDB...")
        db = couch["ecosystem"]
    yield db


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
        "description": "A CouchDB-backed ecosystem",
        "baseUrl": str(request.base_url),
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
    hash_value = hash_value.strip().upper()
    with db_connect() as db:  # type: couchdb.Database
        if hash_value in db:
            result = db[hash_value]
            couch_rec = CouchRecord.model_validate(result)
            perm_bytes = base64.b64decode(couch_rec.permanent_b64_bytes)
            retrieved_hash = sha256(perm_bytes).digest().hex().upper()

            # If hashes do not match, return an HTTP 500 error with some information
            if hash_value != retrieved_hash:
                try:
                    json_model = json.loads(perm_bytes.decode())
                    json_error = None
                except json.JSONDecodeError as ex:
                    json_error = str(ex)
                    json_model = None
                error_msg = {
                    "error": "The hash value does not match the hash value of the data retrieved",
                    "providedHash": hash_value,
                    "retrievedHash": retrieved_hash,
                    "invalidRecord": {
                        "rawInvalidRecordJson": json_model,
                        "jsonError": json_error,
                        "rawInvalidRecordText": perm_bytes.decode("utf-8"),
                        "rawInvalidRecordB64": base64.b64encode(perm_bytes).decode("ascii"),
                    }
                }
                raise HTTPException(status_code=500, detail=error_msg)

            return Response(content=perm_bytes, media_type="application/json")
        else:
            return Response(status_code=404, content=f"Hash {hash} not found")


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

    # Step 3: Write to CouchDB
    with db_connect() as db:
        couch_record = CouchRecord(
            _id=perm_hash,
            event_type=record.event_type,
            permanent_b64_bytes=base64.b64encode(perm_bytes).decode("utf-8"),
            permanent_hash=perm_hash)
        data_to_save = couch_record.model_dump(by_alias=True)
        result = db.save(data_to_save)
        assert result[0] == perm_hash

    # Step 4: Create traceability link
    link = create_traceability_link(request=request, hash=perm_hash)
    return link


@app.get("/records/fetch-all")
async def records_fetch_all_query(request: Request,
                                  event_type: Annotated[str, Query(alias="type")] = None
                                  ) -> FetchRecordsResponse:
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
        # This is where we fetch a single event type
        response = FetchRecordsResponse()
        event_type = event_type.strip().lower()
        with db_connect() as db:
            for doc in db.find({'selector': {'event_type': event_type}}):
                couch_rec = CouchRecord.model_validate(doc)
                _rec = TraceabilityRecord.validate_based_on_event_type(base64.b64decode(couch_rec.permanent_b64_bytes))
                _link = create_traceability_link(request=request, hash=couch_rec.permanent_hash)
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


class RecordCountMeta(BaseModel):
    count_by_event_type: Dict[str, int] = Field(default=dict)


def load_record_count_meta() -> Dict[str, int]:
    meta = {}

    with db_connect() as db:
        # If this is the first time, we need to create this view that helps us count records by event_type
        if '_design/event_counts' not in db:
            db.save({
                '_id': '_design/event_counts',
                'views': {
                    'by_event_type': {
                        'map': """
                            function(doc) {
                                if (doc.event_type) {
                                    emit(doc.event_type, 1);
                                }
                            }
                            """,
                        'reduce': "_sum"
                    }
                }
            })

        results = db.view('event_counts/by_event_type', group=True)
        meta = {r.key: r.value for r in results}

    return meta
