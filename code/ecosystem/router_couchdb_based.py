#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ecosystem backed by a CouchDB database.


If you need to fire up a CouchDB database, you might try using a Docker compose file like so:

volumes:
  couchdb_data:

services:
  couchdb:
    image: couchdb:latest
    ports:
      - "5984:5984"
    environment:
      - COUCHDB_USER=admin
      - COUCHDB_PASSWORD=changeme
    volumes:
      - couchdb_data:/opt/couchdb/data

"""
import base64
import json
import logging
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from typing import Optional, Dict, Annotated, List

import couchdb
from fastapi import Response, Request, HTTPException, Query
from pydantic import BaseModel, Field
from starlette.responses import RedirectResponse

from .app import BackendRouter
from .config_data import ConfigData
from .ecosystem_models import (
    DataBlockDefinition,
    EventTypeMapping,
    RecordLocationPair,
    RecordTypes,
    TraceabilityLink,
    TraceabilityRecord,
)

logger = logging.getLogger(__name__)


class CouchDbRouter(BackendRouter):
    def __init__(self, ):
        """Creates the Router but this will happen at import, so we want nothing significant
        to happen in the constructor.
        Instead, the configure() function must be called to set up the router."""
        super().__init__()
        self.couch: Optional[couchdb.Server] = None
        self.db_name: Optional[str] = None
        self.config_file: Optional[Path] = None

    def configure(self,
                  username: str = None,
                  password: str = None,
                  hostname: str = None,
                  port: int = None,
                  db_name: str = None,
                  config: ConfigData = None,
                  ) -> "CouchDbRouter":
        if config is not None:
            # Use the passed config options
            self.config_data = config
        if self.config_data is None:
            # Make sure we at least don't have a None value
            self.config_data = ConfigData()

        username = username if username is not None else config.get("couchdb", {}).get("username")
        password = password if password is not None else config.get("couchdb", {}).get("password")
        hostname = hostname if hostname is not None else config.get("couchdb", {}).get("hostname", "localhost")
        port = port if port is not None else config.get("couchdb", {}).get("port", 5984)
        self.db_name = db_name if db_name is not None else config.get("couchdb", {}).get("dbName", "ecodb")
        self.couch = couchdb.Server(f"http://{username}:{password}@{hostname}:{port}")
        try:
            with self.db_connect() as _:
                ...
        except Exception as ex:
            logger.warning(f"Error while connecting to CouchDB: {ex}")

    @contextmanager
    def db_connect(self) -> couchdb.Database:
        if self.db_name not in self.couch:
            db = self.couch.create(self.db_name)
        else:
            db = self.couch[self.db_name]
        yield db


router = CouchDbRouter()


class CouchRecord(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    event_type: Optional[str] = Field(title="Event type", default=None)
    permanent_b64_bytes: Optional[str] = Field(title="Permanent bytes", default=None)
    permanent_hash: Optional[str] = Field(title="Permanent hash", default=None)


# ########################
# E N D P O I N T S
#

@router.get("/")
async def root():
    """Redirects to /docs"""
    return RedirectResponse(url='/docs')


@router.get("/health")
async def health_check():
    """Health check to verify CouchDB connectivity."""
    try:
        _ = router.couch.version()
        return {"detail": {"status": "ok"}}
    except Exception as ex:
        raise HTTPException(status_code=503, detail={"status": "degraded", "error": str(ex)})


@router.get("/info")
async def info(request: Request) -> Dict:
    """Return some basic info about this ecosystem.
    This can help if you're firing up a lot of backends."""
    try:
        meta = load_record_count_meta()
        couchdb_msg = f"CouchDB v{router.couch.version()}"
    except Exception as ex:
        meta = {}
        couchdb_msg = str(ex)

    response = {
        "title": router.app.title,
        "description": "A CouchDB-backed ecosystem",
        "baseUrl": str(router.base_url(request)),
        "recordCounts": meta,
        "couchDb": couchdb_msg,
    }
    return response


@router.get("/records/fetch")
async def records_fetch_query(hash_value: str = Query(alias="hash")) -> Optional[TraceabilityRecord]:
    """
    Returns a single TraceabilityRecord based on its hash value.

    A hash value does not need to be the identifying marker by which a record is retrieved,
    but it is a very natural and convenient one, so that's what we have chosen here.

    Handles the case with query parameter, eg, /records/fetch?hash=ABCDEFGHEXVALUEHASH.
    We have to do these shenanigans because 'hash' is a Python built-in word, and causes
    problems if we use it as a variable name, yet we want 'hash' to be the query parameter key."""
    return await records_fetch_path(hash_value)


@router.get("/records/fetch/{hash_value}")
async def records_fetch_path(hash_value: str) -> Optional[TraceabilityRecord]:
    """Retrieves the permanent record for a TraceabilityRecord object.
    Links to this endpoint are the Traceability Links that show
    up in records such as AssembleRecord or ShipRecord.
    If the record does not exist, this will raise a 404 error.
    The endpoint can be /records/fetch/ABCDEFGHEXVALUEHASH or
    /records/fetch?hash=ABCDEFGHEXVALUEHASH.
    """
    hash_value = hash_value.strip().upper()
    with router.db_connect() as db:  # type: couchdb.Database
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
            return Response(status_code=404, content=f"Hash {hash_value} not found")


@router.post("/records/create")
async def records_create(request: Request, record: RecordTypes) -> TraceabilityLink:
    """
    Creates a new TraceabilityRecord object that is posted to it and returns a
    TraceabilityLink object in response.
    """
    # Step 1: Set up permanent data and hash
    perm_json_string = record.model_dump_json(indent=2, by_alias=True)
    perm_bytes = perm_json_string.encode('utf-8')
    perm_hash = sha256(perm_bytes).digest().hex().upper()

    # Step 3: Write to CouchDB
    with router.db_connect() as db:
        couch_record = CouchRecord(
            _id=perm_hash,
            event_type=record.event_type,
            permanent_b64_bytes=base64.b64encode(perm_bytes).decode("utf-8"),
            permanent_hash=perm_hash)
        data_to_save = couch_record.model_dump(by_alias=True)
        result = db.save(data_to_save)
        assert result[0] == perm_hash

    # Step 4: Create traceability link
    link = router.create_traceability_link(request=request, hash=perm_hash)
    return link


@router.get("/records/fetch-all")
async def records_fetch_all_query(request: Request,
                                  event_types: Annotated[str, Query(alias="types")] = None
                                  ) -> List[RecordLocationPair]:
    """ """
    return await records_fetch_all_path(request=request, event_types=event_types)


@router.get("/records/fetch-all/{event_types}")
async def records_fetch_all_path(request: Request, event_types: str = None) -> List[RecordLocationPair]:
    """PROBABLY NOT FOR PRODUCTION.
    Returns all records of all types or just the requested type.
    This is helpful during development, but in production the idea is that a query
    cannot just return all records.
    Possibly a layer of features could be added to view an organization's own records, but this
    is not addressed here.
    """
    # Step 1: If the type 'all' is used, then include all the types
    if not event_types or event_types.lower() == "all":
        event_types = ",".join(EventTypeMapping.keys())

    # Step 2: Make a list of event types, even if a list of one
    event_types = [e.strip() for e in event_types.split(",")]
    response: List[RecordLocationPair] = list()

    for _type in event_types:
        with router.db_connect() as db:
            for doc in db.find({'selector': {'event_type': _type}}):
                couch_rec = CouchRecord.model_validate(doc)
                _rec = TraceabilityRecord.validate_based_on_event_type(base64.b64decode(couch_rec.permanent_b64_bytes))
                _link = router.create_traceability_link(request=request, hash=couch_rec.permanent_hash)
                response.append(RecordLocationPair(record=_rec, link=_link))

    return response


@router.get("/datablocktypes/fetch-all")
def data_block_types_fetch_all_query() -> dict[str, DataBlockDefinition]:
    """Find all the data block types that this ecosystem supports, and return their definitions."""
    return router.load_data_block_definitions()


# ########################
# S U P P O R T
#

# def create_traceability_link(request: Request, hash: str) -> TraceabilityLink:
#     """Creates a permanent link based on the base URL for the endpoint calling it."""
#     absolute_url = urljoin(str(request.base_url), router.url_path_for("records_fetch_path", hash_value=hash))
#     return TraceabilityLink(
#         resource_link=absolute_url,
#         resource_hash=hash
#     )


def load_record_count_meta() -> Dict[str, int]:
    with router.db_connect() as db:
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
