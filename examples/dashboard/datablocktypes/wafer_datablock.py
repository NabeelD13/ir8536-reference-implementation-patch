#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
This is an example of making a Pydantic model manually based on the wafer.yml file.

"""
import json
import logging
from typing import Optional

from pydantic import Field

from ecosystem_models import BaseSchema

logger = logging.getLogger(__name__)


class WaferDataBlock(BaseSchema):
    """A data block definition for typeId=wafer"""
    # data_block_type_id: str = "wafer"
    material: Optional[str] = Field(default=None, title="The material used in the wafer")
    size: Optional[float] = Field(default=None, title="The size of the wafer")
    units: Optional[str] = Field(default=None, title="The units used to describe the size")


if __name__ == '__main__':
    record = WaferDataBlock()
    print(json.dumps(record.model_json_schema(), indent=2))
