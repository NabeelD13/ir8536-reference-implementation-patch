# -*- coding: utf-8 -*-
"""
Pydantic models for the ecosystem record-keeping data.
These are not strictly necessary -- just aids to help in Python development.
The entire ecosystem can be accessed with just manually-create json files as well.

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Literal, Union, TypeVar, Generic, Any, Type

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
        serialize_by_alias=True,
    )


class SupplementalLink(BaseSchema):
    """A SupplementalLink is an optional part of a TraceabilityRecord and points to extra
    material such as product documentation, specifications, licenses, etc."""
    data_type_id: Optional[str] = Field(default=None)
    resource_link: Optional[str] = Field(default=None)
    parameter_block: Optional[Dict[str, str]] = Field(default_factory=dict)
    resource_hash: Optional[str] = Field(default=None)


class TraceabilityLink(BaseSchema):
    """A TraceabilityLink is part of records such as AssembleRecord or ShipRecord and point to
    another TraceabilityRecord that comprise the whole."""
    resource_link: Optional[str] = Field(default=None)
    parameter_block: Optional[Dict[str, str]] = Field(default_factory=dict)
    resource_hash: Optional[str] = Field(default=None)


class TraceabilityRecord(BaseSchema):
    """This is the main record type that represents a record in a traceability chain.
    The various subclasses include specific fields for that type."""
    record_id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()),
                                     title="Globally unique identifier for this record")
    event_occurrence_timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    event_recorded_timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    organization_id: Optional[str] = Field(default=None, title="Organization identifier, might require dereferencing")
    organization_unit_id: Optional[str] = Field(default=None,
                                                title="Organization unit identifier, might require dereferencing")
    event_type: EventTypesHint = Field(title="Event type: make, assemble, etc")

    @property
    def supplemental_links(self) -> Optional[List[SupplementalLink]]:
        """Returns the supplemental links for the record, using a common property name
        since each subclass uses a different field name, eg,
        'make_supplemental_links' for make records.
        Guaranteed to return a list, possibly empty, unless the event type is not supported."""
        if self.event_type in ("make", "assemble", "ship", "receive", "employ"):
            links = getattr(self, f"{self.event_type}_supplemental_links")
            if links is None or not isinstance(links, list):
                # Has not yet been set, so make sure we have a live list
                links = []
                setattr(self, f"{self.event_type}_supplemental_links", links)
            return links
        # Else return None

    @property
    def component_event_links(self) -> Optional[List[TraceabilityLink]]:
        """Returns the component links for the record, using a common property name
        since each subclass uses a different field name, eg,
        'assembly_component_event_links' for assemble records.
        Guaranteed to return a list, possibly empty, unless the event type is not supported.
        """
        if self.event_type in ("assemble", "employ"):
            links = getattr(self, f"{self.event_type}_component_event_links")
            if links is None:
                # Has not yet been set, so make sure we have a live list
                links = []
                setattr(self, f"{self.event_type}_component_event_links", links)
            return links
        elif self.event_type == "ship":
            link = getattr(self, f"{self.event_type}_component_event_link")
            if link is not None:
                return [link]
            else:
                return []
        elif self.event_type == "receive":
            link = getattr(self, f"{self.event_type}_event_link")
            if link is not None:
                return [link]
            else:
                return []
        # Else return None

    @component_event_links.setter
    def component_event_links(self, links: List[TraceabilityLink]):
        if self.event_type in ("assemble", "employ"):
            setattr(self, f"{self.event_type}_component_event_links", links)
        elif self.event_type == "ship":
            if links and len(links) > 1:
                raise RuntimeWarning(f"Ship event cannot contain more than one component link")
            elif len(links) == 1:
                setattr(self, f"{self.event_type}_component_event_link", links[0])
            else:
                setattr(self, f"{self.event_type}_component_event_link", None)

        elif self.event_type == "receive":
            if links and len(links) > 1:
                raise RuntimeWarning(f"Receive event cannot contain more than one component link")
            elif len(links) == 1:
                setattr(self, f"{self.event_type}_event_link", links[0])
            else:
                setattr(self, f"{self.event_type}_event_link", None)

    @property
    def event_type_id(self) -> Optional[str]:
        field = f"{self.event_type}_type_id"
        try:
            return getattr(self, field) if field else None
        except Exception as ex:
            logger.debug(f"Error inferring event_type_id from object {self}: {ex}")
            return None

    @event_type_id.setter
    def event_type_id(self, val: str):
        field = f"{self.event_type}_type_id"  # ex: make_type_id, assemble_type_id
        setattr(self, field, val)

    @property
    def data_block(self) -> Optional[Dict]:
        if self.event_type in ("make", "assemble", "ship", "receive", "employ"):
            data = getattr(self, f"{self.event_type}_data_block")
            if data is None or not isinstance(data, dict):
                # Has not yet been set, so make sure we have a live dict
                data = {}
                setattr(self, f"{self.event_type}_data_block", data)
            return data

    @data_block.setter
    def data_block(self, val: Dict):
        field = f"{self.event_type}_data_block"
        setattr(self, field, val)

    @property
    def primary_name_id(self) -> Optional[str]:
        """Will return whatever proper field value according to subclass,
        eg, a MakeRecord will return the value of the product_id field."""
        field = {
            "make": "product_id",  # Doesn't follow naming convention
            "assemble": "assemble_id",
            "ship": "ship_id",
            "receive": "receive_id",
            "employ": "employ_id",
        }.get(self.event_type)
        try:
            return getattr(self, field) if field else None
        except Exception as ex:
            logger.debug(f"Error getting primary_name_id from object {self}: {ex}")
            return None

    @primary_name_id.setter
    def primary_name_id(self, val: str):
        field = {
            "make": "product_id",
            "assemble": "assemble_id",
            "ship": "ship_id",
            "receive": "receive_id",
            "employ": "employ_id",
        }.get(self.event_type)
        if field:
            setattr(self, field, val)
        else:
            raise RuntimeWarning(f"No field name could be determined for event type {self.event_type}")

    @classmethod
    def validate_based_on_event_type(cls, data: Union[str, bytes, Dict]) -> Optional["TraceabilityRecord"]:
        """Validates and returns the appropriate model type based on the event_type field.
        Returned instance will be one of the subclasses of TraceabilityRecordData."""

        # Step 1: Make sure we have a dict object to work with
        if isinstance(data, bytes):
            data = json.loads(data.decode("utf-8"))
        if isinstance(data, str):
            data = json.loads(data)

        # Step 2: Instantiate based on event type
        evt_type_lower = data.get("eventType", "").lower()
        record: Optional[Type[TraceabilityRecord]]

        # Step 3: Look up class for event type
        kls = EventTypeMapping.get(evt_type_lower, EventTypeMapping["default"])
        # noinspection PyTypeChecker
        record = kls.model_validate(data)

        return record


class MakeRecord(TraceabilityRecord):
    """This represents an object that is being introduced into the traceability chain and is not derived
    from anything else in the traceability chain. This might be a raw material used in manufacturing or it
    might be a complete product that is being introduced to the traceability chain but does not have any
    traceability into its origin."""
    event_type: str = "make"
    product_id: Optional[str] = Field(default=None)
    make_type_id: Optional[str] = Field(default=None)
    make_data_block: Optional[Dict[str, Any]] = Field(default_factory=dict)
    make_supplemental_links: Optional[List[SupplementalLink]] = Field(default_factory=list)


class AssembleRecord(TraceabilityRecord):
    """An AssembleRecord consists of one or more MakeRecords, ReceiveRecords, or other AssembleRecords
    and represents a grouping of all these into one object, for example, a smart lightbulb that consists
    of some microchips, some firmware, some software, etc."""
    event_type: str = "assemble"
    assemble_id: Optional[str] = Field(default=None)
    assemble_type_id: Optional[str] = Field(default=None)
    assemble_data_block: Optional[Dict[str, Any]] = Field(default_factory=dict)
    assemble_component_event_links: Optional[List[TraceabilityLink]] = Field(default_factory=list)
    assemble_supplemental_links: Optional[List[SupplementalLink]] = Field(default_factory=list)


class ShipRecord(TraceabilityRecord):
    """A ShipRecord represents a single TraceabilityRecord being transferred from one organization
    to another.  Although multiple items might be included in one physical shipment, a single ShipRecord
    should be created for each object in the shipment."""
    event_type: str = "ship"
    ship_id: Optional[str] = Field(default=None)
    ship_type_id: Optional[str] = Field(default=None)
    ship_data_block: Optional[Dict[str, Any]] = Field(default_factory=dict)
    ship_component_event_link: Optional[TraceabilityLink] = Field(default=None)
    # ship_component_event_links: Optional[List[TraceabilityLink]] = Field(default_factory=list)
    ship_supplemental_links: Optional[List[SupplementalLink]] = Field(default_factory=list)


class ReceiveRecord(TraceabilityRecord):
    """A ReceiveRecord is created by the receiving organization when an object comes into their control.
    It links back to a single ShipRecord, which in turns links back to a single TraceabilityRecord/object.
    A ReceiveRecord itself might then be included in an AssembleRecord by the new organization."""
    event_type: str = "receive"
    receive_id: Optional[str] = Field(default=None, title="Globally unique identifier for this shipment")
    receive_type_id: Optional[str] = Field(default=None)
    receive_data_block: Optional[Dict[str, Any]] = Field(default_factory=dict)
    receive_event_link: Optional[TraceabilityLink] = Field(default=None, title="Points to the ship event")
    receive_supplemental_links: Optional[List[SupplementalLink]] = Field(default_factory=list)


class EmployRecord(TraceabilityRecord):
    """An EmplyRecord represents an object being put into use for some real world purpose, for example,
    an access panel being installed at a particular entrance at a particular facility."""
    event_type: str = "employ"
    employ_id: Optional[str] = Field(default=None, title="Globally unique identifier for this employ")
    employ_type_id: Optional[str] = Field(default=None)
    employ_data_block: Optional[Dict[str, Any]] = Field(default_factory=dict)
    employ_component_event_links: Optional[List[TraceabilityLink]] = Field(default_factory=list)
    employ_supplemental_links: Optional[List[SupplementalLink]] = Field(default_factory=list)


T = TypeVar("T")

RecordTypes = Union[TraceabilityRecord, MakeRecord, AssembleRecord, ShipRecord, ReceiveRecord, EmployRecord]


class RecordLocationPair(BaseSchema, Generic[T]):
    """This construct is used to gather both a TraceabilityObject and a TraceabilityLink
    that points to that object."""
    record: Union[
        TraceabilityRecord,
        MakeRecord,
        AssembleRecord,
        ShipRecord,
        ReceiveRecord,
        EmployRecord] = Field()
    link: TraceabilityLink = Field()


class ErrorNote(BaseSchema):
    error: str = Field(title="The error message")
    data: Any = Field(default=None, title="Associated data with the error")


EventTypeMapping: Dict[str, type[TraceabilityRecord]] = {
    "make": MakeRecord,
    "assemble": AssembleRecord,
    "ship": ShipRecord,
    "receive": ReceiveRecord,
    "employ": EmployRecord,
    "default": TraceabilityRecord,
}


class DataBlockProperty(BaseSchema):
    description: str = Field(title="Description of the data field")
    type: str = Field(title="Type of the data block, eg, string or number")


class DataBlockDefinition(BaseSchema):
    name: str = Field(title="Name of the dataBlockType", default=None)
    event_types: list[str] = Field(title="List of record types, eg, make, assemble that use this data block type",
                                   default_factory=list)
    properties: dict[str, DataBlockProperty] = Field(title="List of fields used in the datablock", default_factory=dict)
