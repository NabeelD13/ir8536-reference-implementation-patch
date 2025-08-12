# -*- coding: utf-8 -*-
"""
This is an example of making a Pydantic model manually based on the software.yml file.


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

from nisttrace.pydantic_models import BaseSchema

logger = logging.getLogger(__name__)


class SoftwareDataBlock(BaseSchema):
    """A data block definition for typeId=software"""
    # data_block_type_id:str = "software"
    name: Optional[str] = Field(default=None, title="The name of the software")
    version: Optional[str] = Field(default=None, title="The version number, usually in 1.2.3 form")
    supplier: Optional[str] = Field(default=None, title="The supplier or maker of the software")
    license: Optional[str] = Field(default=None, title="The license type for the software")


if __name__ == '__main__':
    record = SoftwareDataBlock()
    print(json.dumps(record.model_json_schema(), indent=2))
