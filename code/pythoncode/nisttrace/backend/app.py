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
import argparse
import base64
import json
import logging
import re
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import Optional, Dict, List, Annotated, Union
from urllib.parse import urljoin

import couchdb
import starlette
import uvicorn
import yaml
from fastapi import FastAPI, Response, Request, HTTPException, Query, APIRouter
from starlette.datastructures import URL
from starlette.responses import RedirectResponse

from nisttrace.config_data import ConfigData
from nisttrace.ecosystem_models import TraceabilityLink, TraceabilityRecord, EventTypeMapping, \
    RecordLocationPair
from ecosystem_models import DataBlockDefinition

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


class BackendRouter(APIRouter):
    def __init__(self, ):
        """ """
        super().__init__()
        self.app: Optional[couchdb.Server] = None
        self.config_data: Optional[ConfigData] = None

    def base_url(self, request: Request = None) -> Optional[URL]:
        base_url = self.config_data.get("resourceLinkBaseUrl")
        if base_url is not None:
            return URL(base_url)
        if request is None:
            logger.warning("Cannot determine a base URL with resourceLinkBaseUrl in "
                           "the config file or a Request object being provided.")
        else:
            return request.base_url

    def create_traceability_link(self, request: Request, hash: str) -> TraceabilityLink:
        """Creates a permanent link based on the base URL for the endpoint calling it."""
        absolute_url = (self.url_path_for('records_fetch_path', hash_value=hash)
                        .make_absolute_url(self.base_url(request)))
        return TraceabilityLink(
            resource_link=str(absolute_url),
            resource_hash=hash
        )

    def load_data_block_definitions(self) -> dict[str, DataBlockDefinition]:
        """Find all the data block types that this ecosystem supports, and return their definitions."""
        result: dict[str, DataBlockDefinition] = {}
        type_dir = self.config_data.get_directory_relative_to_config_file("dataBlockTypesDir") or Path()
        if type_dir.is_dir():
            for candidate_file in type_dir.glob("*.yml"):
                try:
                    with open(candidate_file) as f:
                        data = yaml.safe_load(f)

                    if isinstance(data, dict):
                        # Build dictionary, adding the name field as we go
                        for name, defn in data.items():
                            model = DataBlockDefinition.model_validate(defn)
                            model.name = name
                            result[name] = model

                except Exception as ex:
                    logger.warning(f"Error while attempting to load data block type definitions "
                                   f"from {candidate_file}: {type(ex)} {str(ex)}")

        return result


def main():
    DEFAULT_NAME = "Untitled"
    DEFAULT_DESCRIPTION = "No description"
    DEFAULT_HOST = "127.0.0.1"
    DEFAULT_PORT = 8000

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", type=str, help="Host address")
    parser.add_argument("-p", "--port", type=int, help="Port number")
    parser.add_argument("-n", "--name", type=str, help="Name of this ecosystem")
    parser.add_argument("-d", "--description", type=str, help="Description of this ecosystem")
    parser.add_argument("--rsrc-link-base-url", type=str,
                        help="Override the base URL used in creating resource links.")
    parser.add_argument("-c", "--config", type=str, help="Configuration file location")
    parser.add_argument("--data-dir", type=str,
                        help="Data directory if using file-based storage")
    parser.add_argument("--data-blocks", type=str,
                        help="Directory where data block type definitions are stored")
    args = parser.parse_args()

    if args.config:
        # Load from config file
        config_data = ConfigData(filename=args.config)
    else:
        # Else load defaults
        config_data = ConfigData()
        config_data.set_runtime_override("name", DEFAULT_NAME)
        config_data.set_runtime_override("description", DEFAULT_DESCRIPTION)
        config_data.set_runtime_override("port", DEFAULT_PORT)
        config_data.set_runtime_override("host", DEFAULT_HOST)

    # Command Line options override config file
    if args.name:
        config_data.set_runtime_override("name", args.name)
    if args.description:
        config_data.set_runtime_override("description", args.description)
    if args.port:
        config_data.set_runtime_override("port", args.port)
    if args.host:
        config_data.set_runtime_override("host", args.host)
    if args.data_dir:
        config_data.set_runtime_override("/textFileBased/dataDir", args.data_dir)
    if args.data_blocks:
        config_data.set_runtime_override("dataBlockTypesDir", args.data_blocks)
    if args.rsrc_link_base_url:
        config_data.set_runtime_override("resourceLinkBaseUrl", args.rsrc_link_base_url)

    app = FastAPI(
        title=config_data.get("name"),
        description=config_data.get("description"),
        version="0.1.0",
    )

    # Run CouchDB version
    if config_data.get("storage") == "couchdb":
        from nisttrace.backend.router_couchdb_based import router as couchdb_router
        couchdb_router.app = app
        couchdb_router.configure(config=config_data)
        app.include_router(couchdb_router)

    # Run Text-file version
    elif config_data.get("storage") == "textFileBased" or not config_data.get("storage"):
        from nisttrace.backend.router_text_based import router as text_router

        text_router.app = app
        text_router.configure(config=config_data)
        app.include_router(text_router)

    print(f"Starting {config_data.get('name')}")
    uvicorn.run(app, host=config_data.get('host'), port=config_data.get('port'))


if __name__ == "__main__":
    main()
