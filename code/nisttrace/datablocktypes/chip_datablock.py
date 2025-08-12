# -*- coding: utf-8 -*-
"""
This is an example of making a Pydantic model manually based on the chip.yml file.

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
from typing import Optional

from pydantic import Field

from code.nisttrace.ecosystem_models import BaseSchema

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
