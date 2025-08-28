#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
This is an example of making a Pydantic model manually based on the chip.yml file.

"""
import json
import logging
from typing import Optional

from pydantic import Field

from ecosystem_models import BaseSchema

logger = logging.getLogger(__name__)


class ChipDataBlock(BaseSchema):
    """A data block definition for typeId=chip"""
    # data_block_type_id: str = "chip"
    arch: Optional[str] = Field(default=None, title="The architecture type")
    speed: Optional[float] = Field(default=None, title="The speed of the chip")
    units: Optional[str] = Field(default=None, title="The units used to describe the speed")


if __name__ == '__main__':
    record = ChipDataBlock()
    print(json.dumps(record.model_json_schema(), indent=2))
