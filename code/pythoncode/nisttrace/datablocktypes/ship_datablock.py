# -*- coding: utf-8 -*-
"""
Data block types related to shipments.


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
from nisttrace.datablocktypes.datablock_base import DataBlockSchemaBase

logger = logging.getLogger(__name__)


class Address(BaseSchema):
    recipient: Optional[str] = Field(default=None, title="Name on the address")
    recipient2: Optional[str] = Field(default=None, title="Second line for name")
    street: Optional[str] = Field(default=None, title="Line 1 of the address")
    street2: Optional[str] = Field(default=None, title="Line 2 of the address")
    city: Optional[str] = Field(default=None, title="City of the address")
    state: Optional[str] = Field(default=None, title="State/province of the address")
    zip: Optional[str] = Field(default=None, title="Zip/postal code of the address")
    country: Optional[str] = Field(default=None, title="Country of the address")


class ShipmentDataBlock(DataBlockSchemaBase):
    """A data block definition for typeId=software"""
    data_block_type_id: str = "shipment"
    agent: Optional[str] = Field(default=None, title="The shipping agent, eg, UPS, FedEx, etc")
    tracking: Optional[str] = Field(default=None, title="The tracking identifier, format varies by agent")
    destination: Optional[Address] = Field(default=None, title="Address where shipment is going")
    sender: Optional[Address] = Field(default=None, title="Where shipment came from")


if __name__ == '__main__':
    record = ShipmentDataBlock()
    print(json.dumps(record.model_json_schema(), indent=2))
