# -*- coding: utf-8 -*-
"""
A very basic Pythonic client for accessing the API HTTP endpoints.
This represents code that would be for implementing the traceability features
in some kind of industry application.  We are using it in the "front end"
web app that's sort of an exploratory tool.

You could of course use any HTTP library and manually create json payloads as well.


NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
import time
from contextlib import contextmanager
from hashlib import sha256
from http import HTTPStatus
from pprint import pprint
from typing import List, Any, Union, Optional, Dict, Generator
from urllib.parse import urljoin

import requests
from pydantic import BaseModel, Field

from .ecosystem_models import TraceabilityRecord, TraceabilityLink, RecordLocationPair, DataBlockDefinition

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


class EcoMeta(BaseModel):
    """This is going to help us load multiple ecosystem instances, same API, different backings."""
    name: Optional[str] = Field(default=None, title="Name of this Ecosystem")
    baseurl: Optional[str] = Field(default=None, title="Base URL of the Ecosystem, eg, http://localhost:8003")
    info: Optional[Dict] = Field(default=None)


class ApiClient:
    """Pythonic client for accessing the HTTP endpoints.
    This is just a notional set of helper functions and should be more fully
    built out for production use."""

    def __init__(self, baseurl: str = None):
        self.baseurl: str = baseurl or "http://localhost:8201"

    @contextmanager
    def get(self, path: str, params: dict = None) -> Generator[requests.Response, None, None]:
        """Helper for executing HTTP GET requests"""
        url = urljoin(self.baseurl, path)
        with requests.Session() as s:
            with s.get(url, params=params) as r:
                yield r

    @contextmanager
    def post(self,
             path: str,
             params: dict = None,
             data: Any = None) -> Generator[requests.Response, None, None]:
        """Helper for executing HTTP POST requests"""
        url = urljoin(self.baseurl, path)

        with requests.Session() as s:
            logger.debug(f"POSTING {url} {data}")
            with s.post(url, params=params, data=data) as r:
                yield r

    def check_online(self) -> bool:
        try:
            _ = self.fetch_info()
            return True
        except Exception as _:
            return False

    def fetch_info(self) -> Optional[Dict]:
        """Retrieves some basic metadata about the ecosystem being queried."""
        endpoint = urljoin(self.baseurl, "/info")
        with self.get(endpoint) as r:
            if r.status_code == HTTPStatus.OK:
                return r.json()

    def fetch_record(self, hash: str) -> TraceabilityRecord:
        endpoint = urljoin(self.baseurl, "records/fetch")
        with self.get(endpoint, params={"hash": hash}) as r:
            if r.status_code == HTTPStatus.OK:
                return TraceabilityRecord.validate_based_on_event_type(r.text)
            else:
                raise RuntimeWarning(f"{r.status_code}: {r.text}")

    def fetch_all_records(self, event_types: Union[str, List[str]] = None) -> List[RecordLocationPair]:
        if isinstance(event_types, list):
            event_types = ",".join(event_types)

        endpoint = urljoin(self.baseurl, "/records/fetch-all")
        with self.get(endpoint, params={"types": event_types}) as r:
            if r.status_code == HTTPStatus.OK:
                return [RecordLocationPair.model_validate(x) for x in r.json()]
            else:
                raise RuntimeWarning(f"{r.status_code}: {r.text}")

    def post_traceability_record(self,
                                 record: TraceabilityRecord,
                                 induce_delay_for_demo: float = 0.3) -> TraceabilityLink:
        """Posts/creates a new traceability record and returns the Traceability Link that
        points to the permanent resource."""
        if induce_delay_for_demo:
            time.sleep(induce_delay_for_demo)
        endpoint = urljoin(self.baseurl, "records/create")

        with self.post(path=endpoint, data=record.model_dump_json()) as r:
            if 200 <= r.status_code <= 299:
                print(json.dumps(r.json(), indent=2))
                # Create link
                return TraceabilityLink.model_validate_json(r.text)
            else:
                raise RuntimeError(f"{r.status_code} {r.status_code} {r.text}")

    def fetch_from_traceability_link(self, link: TraceabilityLink) -> TraceabilityRecord:
        """Given a traceability link, fetch that object at the other end.
        The link might not point to the ecosystem represented by this API Client, but it should
        be able to retrieve the resource from whatever endpoint is represented.
        In this example implementation, it has only been tested among the three different
        ecosystem technologies (blockchain, sqlite, text files)."""
        url = link.resource_link
        params = link.parameter_block
        with self.get(url, params=params) as r:
            # async with aiohttp.ClientSession() as s:
            #     async with s.get(url, params=params) as r:
            # Verify good HTTP response
            if r.status_code != 200:
                raise RuntimeError(f"{r.status_code} {r.text}")

            # Verify Hash
            text = r.text
            retrieved_hash = sha256(text.encode()).digest().hex().upper()
            if not link.resource_hash:
                logger.warning(f"No resource hash was provided in link record -- "
                               f"cannot verify downloaded data (hash={retrieved_hash})")
            else:
                if retrieved_hash != link.resource_hash.upper():
                    raise RuntimeError(f"Rejecting download with hashes that do not match: "
                                       f"provided={link.resource_hash}, retrieved={retrieved_hash}")

            # Now create object
            record = TraceabilityRecord.validate_based_on_event_type(text)
            return record

    def fetch_data_block_definitions(self, event_type: str = None) -> dict[str, DataBlockDefinition]:
        """Returns the data block definitions that are supported by this ecosystem.
        For this example code, all of the ecosystems return the same static list of data block definitions,
        but in production it would make sense that this would reference a dynamic list of data block definitions
        as defined by various industries."""

        endpoint = urljoin(self.baseurl, "/datablocktypes/fetch-all")
        with self.get(endpoint) as r:
            if r.status_code == 200:
                data = r.json()
                definitions = {n: DataBlockDefinition.model_validate(d) for n, d in data.items()}
                if event_type:
                    definitions = {k: v for k, v in definitions.items() if event_type in v.event_types}
                return definitions
            else:
                stat = HTTPStatus(r.status_code)
                return {"error": f"{stat.value} {stat.name} {stat.description}"}
