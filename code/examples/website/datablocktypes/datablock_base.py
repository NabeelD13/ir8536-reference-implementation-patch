# # -*- coding: utf-8 -*-
# """
# Superclass for datablock examples.
#
#
# NOTICE
#
# This software (or technical data) was produced for the U. S.
# Government under contract SB-1341-14-CQ-0010, and is subject to the
# Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)
#
# © 2025 The MITRE Corporation.
# """
# import logging
# from typing import Literal
#
# from pydantic import BaseModel, Field, ConfigDict
# from pydantic.alias_generators import to_camel
#
# EventTypesHint = Literal["make", "assemble", "ship", "receive", "employ"]  # Type hinting
#
# logger = logging.getLogger(__name__)
#
# __author__ = "Robert Harder, PhD"
# __email__ = "rharder@mitre.org"
#
#
# class BaseSchema(BaseModel):
#     model_config = ConfigDict(
#         alias_generator=to_camel,
#         populate_by_name=True,
#         from_attributes=True,
#     )
#
#
# class DataBlockSchemaBase(BaseSchema):
#     data_block_type_id: str = Field(title="The type ID that will appear in various Make/Assemble/etc records. "
#                                           "(subclasses should override this field and provide a value)", )
