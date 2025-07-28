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
from typing import Optional, Dict, List, Annotated
from urllib.parse import urljoin

import couchdb
import uvicorn
import yaml
from fastapi import FastAPI, Response, Request, HTTPException, Query, APIRouter
from starlette.responses import RedirectResponse

from nisttrace.pydantic_models import TraceabilityLink, TraceabilityRecord, EventTypeMapping, \
    RecordLocationPair

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


class BackendRouter(APIRouter):
    def __init__(self, ):
        """ """
        super().__init__()
        self.app: Optional[couchdb.Server] = None



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host address")
    # parser.add_argument("-p", "--port", type=int, default=8000, help="Port number")
    # parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    # parser.add_argument("-n", "--name", default="Unnamed", type=str, help="Name of this ecosystem")
    # parser.add_argument("--couchdb", action="store_true", help="Use CouchDB")
    # parser.add_argument("-e", "--eco-dir", type=str, help="Ecosystem configuration directory")
    parser.add_argument("-c", "--config", type=str, help="Configuration file location")
    args = parser.parse_args()

    # Need to get a few parameters from the config file
    # if args.eco_dir:
    #     config_dir: Path = Path(args.eco_dir) if args.eco_dir else Path()
    #     config_file = config_dir / "ecoconfig.yml"
    #     try:
    #         with open(config_file, "r") as f:
    #             config_data = yaml.safe_load(f)
    #     except FileNotFoundError:
    #         print(f"Could not find config file {config_file.resolve()}", file=sys.stderr)
    #         parser.print_help()
    #         sys.exit(1)
    if args.config:
        config_file = Path(args.config)
        try:
            with open(config_file, "r") as f:
                config_data = yaml.safe_load(f)
        except FileNotFoundError:
            print(f"Could not load config file {config_file.resolve()}", file=sys.stderr)
            parser.print_help()
            sys.exit(2)
    else:
        print("No configuration file specified or found.", file=sys.stderr)
        parser.print_help()
        sys.exit(3)

    app_title = config_data.get("name")
    app_descr = config_data.get("description")
    app = FastAPI(
        title=app_title,
        description=app_descr,
        version="0.1.0",
    )



    # Run CouchDB version
    if config_data.get("storage") == "couchdb":
        from nisttrace.backend.router_couchdb_based import router as couchdb_router

        couchdb_router.app = app
        couchdb_router.configure(config_file=config_file)
        app.include_router(couchdb_router)

    # Run Text-file version
    elif config_data.get("storage") == "textFileBased":
        from nisttrace.backend.router_text_based import router as text_router

        text_router.app = app
        text_router.configure(config_file=config_file)
        app.include_router(text_router)
    else:
        print("No storage specified or found.", file=sys.stderr)
        sys.exit(5)

    port = int(config_data.get("port"))

    print(f"Starting {app_title}")
    uvicorn.run(app, host=args.host, port=port)


if __name__ == "__main__":
    main()
