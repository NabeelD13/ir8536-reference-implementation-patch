# -*- coding: utf-8 -*-
"""



NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import logging
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict
from pydantic.alias_generators import to_camel

EventTypesHint = Literal["make", "assemble", "ship", "receive", "employ"]  # Type hinting

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class DataBlockProperty(BaseSchema):
    # name: str = Field(title="Name of the data block type, eg, architecture")
    description: str = Field(title="Description of the data field")
    type: str = Field(title="Type of the data block, eg, string or number")


class DataBlockDefinition(BaseSchema):
    name: str = Field(title="Name of the dataBlockType", default=None)
    event_types: list[str] = Field(title="List of record types, eg, make, assemble that use this data block type",
                                   default_factory=list)
    properties: dict[str, DataBlockProperty] = Field(title="List of fields used in the datablock", default_factory=dict)
