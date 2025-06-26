# -*- coding: utf-8 -*-
"""
Populate some data.


NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
import uuid
from typing import List, Tuple

import requests
import streamlit as st

from nisttrace.api_client import ApiClient, EcoMeta
from nisttrace.datablocktypes.chip_datablock import ChipDataBlock
from nisttrace.datablocktypes.ship_datablock import Address
from nisttrace.datablocktypes.ship_datablock import ShipmentDataBlock
from nisttrace.datablocktypes.wafer_datablock import WaferDataBlock
from nisttrace.frontend.ecosystems import show_all_ecosystem_widget
from nisttrace.frontend.graph import show_graph
from nisttrace.pydantic_models import RecordLocationPair, MakeRecord, ShipRecord, ReceiveRecord, \
    AssembleRecord, EmployRecord

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)
for hush in ("PIL", "urllib3", "sqlitedict", "spaceutils", "astrostandards"):
    logging.getLogger(hush).setLevel(logging.WARNING)


def run():
    st.set_page_config(page_title="Populate Some Data")
    st.header("Populate Some Data")

    eco_clients = show_all_ecosystem_widget()
    eco_clients_online: List[Tuple[EcoMeta, ApiClient]] = [c for c in eco_clients if c[1].check_online()]

    client_elect = None
    client_optech = None
    client_crit = None

    # Need to find which client to use for each of populating data
    for _eco, _client in eco_clients_online:
        if "lectronic" in _eco.name:
            client_elect = _client
        elif "perational" in _eco.name:
            client_optech = _client
        elif "ritical" in _eco.name:
            client_crit = _client

    # If any were blank, then see if we can grab at least *some* eco system to use for demo
    if client_elect is None:
        client_elect = next(iter(eco_clients_online), (None, None))[1]
    if client_optech is None:
        client_optech = next(iter(eco_clients_online), (None, None))[1]
    if client_crit is None:
        client_crit = next(iter(eco_clients_online), (None, None))[1]

    if client_elect is None or client_optech is None or client_crit is None:
        st.warning("Could not load all the ecosystems")
        st.code(client_elect)
        st.code(client_optech)
        st.code(client_crit)
        st.stop()

    # Populate!
    records = None
    go_doc = st.button("Populate Manufacturing Value Chain Example")
    if go_doc and not records:
        records = populate_sample_data_figure_1(client_elect=client_elect,
                                                client_optech=client_optech,
                                                client_crit=client_crit)

    # go_addl = st.button("Populate from Additional Example")
    # if go_addl and not records:
    #     records = populate_sample_data_additional_example(client_elect=client_elect,
    #                                                       client_optech=client_optech,
    #                                                       client_crit=client_crit)

    if records:
        st.session_state.added_records = records
    if "added_records" in st.session_state:
        selected_rec_loc = show_graph(st.session_state.added_records, None)

        if selected_rec_loc:
            st.write("Selected Node:")
            st.link_button(label=f"""View Permanent Record for 
    
    **{selected_rec_loc.record.primary_name_id}**
    
    {str(selected_rec_loc.link.resource_link)[:70]}...""",
                           url=selected_rec_loc.link.resource_link)


def populate_sample_data_figure_1(
        client_elect: ApiClient,
        client_optech: ApiClient,
        client_crit: ApiClient
) -> List[RecordLocationPair]:
    """From Figure 1 in the document"""

    st.markdown("""
      <style>
      .colored-square-micro {
          margin-top: 10px;
          margin-right: 1em;
          corner-radius: 5px;
          width: 30px;
          height: 30px;
          background-color: green;
          float:left;
      }
      </style>
      """, unsafe_allow_html=True)
    st.markdown("<div class='colored-square-micro'></div><h3>Starting with Microelectronics ecosystem</h3>",
                unsafe_allow_html=True)
    # st.subheader("Starting with Microelectronics ecosystem")
    records: List[RecordLocationPair] = []

    micro_company_name = "Microelectronics MEP-001"
    optech_company_name = "Operational Technology OT-001"
    crit_company_name = "Critical Infrastructure CI-001"

    # Ecosystem 1: Microelectronics
    st.write(f"{micro_company_name} makes a chip…")
    chip_make = MakeRecord(
        product_id=f"chip-2000-{str(uuid.uuid4())[:8]}",
        organization_id=micro_company_name,
        make_type_id="chip",
        make_data_block=ChipDataBlock(
            arch="arm64",
            speed=1.2,
            units="Ghz"
        ).model_dump(by_alias=True))
    chip_make_link = client_elect.post_traceability_record(chip_make)
    st.caption(f"{chip_make.primary_name_id} {chip_make_link.resource_link}")
    records.append(RecordLocationPair(record=chip_make, link=chip_make_link))
    st.json(requests.get(chip_make_link.resource_link).json(), expanded=False)

    st.write(f"{micro_company_name} ships the chip to {optech_company_name}…")
    ship_chip = ShipRecord(
        ship_id=f"Ship chip to {optech_company_name}: {chip_make.primary_name_id}",
        organization_id=micro_company_name,
        ship_component_event_link=chip_make_link,
        ship_type_id="shipment",
        ship_data_block=ShipmentDataBlock(
            agent="UPS",
            tracking=str(uuid.uuid4())[:12],
            destination=Address(
                recipient=optech_company_name,
                recipient2="John Doe",
                street="123 Main St",
                city="Normalville",
                state="CO",
                zip="80918",
                country="USA"
            ),
            sender=Address(
                recipient=micro_company_name,
                street="9876 County Rd 12",
                city="Cody",
                state="WY",
                zip="82414",
                country="USA"
            )
        ).model_dump(by_alias=True),
    )
    ship_chip_link = client_elect.post_traceability_record(ship_chip)
    st.caption(f"{ship_chip.primary_name_id} {ship_chip_link.resource_link}")
    records.append(RecordLocationPair(record=ship_chip, link=ship_chip_link))
    st.json(requests.get(ship_chip_link.resource_link).json(), expanded=False)

    # Ecosystem 2: Op Tech
    st.markdown("""
      <style>
      .colored-square-optech {
          margin-top: 10px;
          margin-right: 1em;
          corner-radius: 5px;
          width: 30px;
          height: 30px;
          background-color: blue;
          float:left;
      }
      </style>
      """, unsafe_allow_html=True)
    st.markdown("<div class='colored-square-optech'></div><h3>Switching to Operational Technology ecosystem</h3>",
                unsafe_allow_html=True)
    # st.subheader("Switching to Operational Techology ecosystem")

    # Pretend we received the shipment link and got the data from there
    st.write(f"{optech_company_name} receives shipment link and verifies contents...")
    chip_rcv: ShipRecord = client_optech.fetch_from_traceability_link(ship_chip_link)
    chip_rcv_item = client_elect.fetch_from_traceability_link(chip_rcv.ship_component_event_link)
    st.caption(f"\tVerified package contained {chip_rcv_item.primary_name_id} "
               f"from {chip_rcv_item.organization_id}")
    recv_chip = ReceiveRecord(
        receive_id=f"Received shipment: '{chip_rcv.primary_name_id}'",
        organization_id=optech_company_name,
        receive_event_link=ship_chip_link,
        receive_type_id="shipment",
        receive_data_block=chip_rcv.data_block,
    )
    recv_chip_link = client_optech.post_traceability_record(recv_chip)
    st.caption(f"{recv_chip.primary_name_id} {recv_chip_link.resource_link}")
    records.append(RecordLocationPair(record=recv_chip, link=recv_chip_link))
    st.json(requests.get(recv_chip_link.resource_link).json(), expanded=False)

    # Optech makes an additional element that will combine with shipped item
    st.write(f"{optech_company_name} manufactures its own firmware…")
    firmware_make = MakeRecord(
        product_id=f"firmware-{str(uuid.uuid4())[:8]}",
        organization_id=optech_company_name,
        organization_unit_id="Firmware Division")
    firmware_make_link = client_optech.post_traceability_record(firmware_make)
    st.caption(f"{firmware_make.primary_name_id} {firmware_make_link.resource_link}")
    records.append(RecordLocationPair(record=firmware_make, link=firmware_make_link))
    st.json(requests.get(firmware_make_link.resource_link).json(), expanded=False)

    st.write(f"{optech_company_name} assembles chip and firmware into Control Panel product…")
    control_panel_asy = AssembleRecord(
        assemble_id=f"control-panel-{str(uuid.uuid4())[:8]}",
        organization_id=optech_company_name,
        assemble_component_event_links=[recv_chip_link, firmware_make_link]
    )
    control_panel_link = client_optech.post_traceability_record(control_panel_asy)
    st.caption(f"Assembles firmware and chip into "
               f"{control_panel_asy.primary_name_id} {control_panel_link.resource_link}")
    records.append(RecordLocationPair(record=control_panel_asy, link=control_panel_link))
    st.json(requests.get(control_panel_link.resource_link).json(), expanded=False)

    st.write(f"{optech_company_name} ships control panel to {crit_company_name}…")
    ship_control_panel = ShipRecord(
        ship_id=f"Ship control panel to {crit_company_name}: {control_panel_asy.primary_name_id}",
        organization_id=optech_company_name,
        ship_component_event_link=control_panel_link,
        ship_type_id="shipment",
        ship_data_block=ShipmentDataBlock(
            agent="UPS",
            tracking=str(uuid.uuid4())[:12],
            sender=Address(
                recipient=optech_company_name,
                street="123 Main St",
                city="Normalville",
                state="CO",
                zip="80918",
                country="USA"
            ),
            destination=Address(
                recipient=crit_company_name,
                recipient2="Michael Smith",
                street="123 Industrial Lane",
                city="Austin",
                state="TX",
                zip="73301",
                country="USA"
            )
        ).model_dump(by_alias=True),
    )
    ship_control_panel_link = client_optech.post_traceability_record(ship_control_panel)
    st.caption(f"{ship_control_panel.primary_name_id} {ship_control_panel_link.resource_link}")
    records.append(RecordLocationPair(record=ship_control_panel, link=ship_control_panel_link))
    st.json(requests.get(ship_control_panel_link.resource_link).json(), expanded=False)

    # Ecosystem 3: Critical Infrastructure
    st.markdown("""
      <style>
      .colored-square-crit {
          margin-top: 10px;
          margin-right: 1em;
          corner-radius: 5px;
          width: 30px;
          height: 30px;
          background-color: red;
          float:left;
      }
      </style>
      """, unsafe_allow_html=True)
    st.markdown("<div class='colored-square-crit'></div><h3>Switching to Critical Infrastructure ecosystem</h3>",
                unsafe_allow_html=True)
    # st.subheader("Switching to Critical Infrastructure ecosystem")

    # Pretend we received the shipment link and got the data from there
    st.write(f"{crit_company_name} receives shipment link and verifies contents...")
    panel_rcv: ShipRecord = client_optech.fetch_from_traceability_link(ship_control_panel_link)
    panel_rcv_item = client_optech.fetch_from_traceability_link(panel_rcv.ship_component_event_link)
    st.caption(f"\tVerified package contained {panel_rcv_item.primary_name_id} "
               f"from {panel_rcv_item.organization_id}")
    recv_panel = ReceiveRecord(
        receive_id=f"Received control panel: {panel_rcv_item.primary_name_id}",
        organization_id=crit_company_name,
        receive_event_link=ship_control_panel_link,
        receive_type_id="shipment",
        receive_data_block=panel_rcv.data_block,
    )
    recv_panel_link = client_crit.post_traceability_record(recv_panel)
    st.caption(f"{recv_panel.primary_name_id} {recv_panel_link.resource_link}")
    records.append(RecordLocationPair(record=recv_panel, link=recv_panel_link))
    st.json(requests.get(recv_panel_link.resource_link).json(), expanded=False)

    # Crit Infra employs the control panel
    st.write(f"{crit_company_name} employs Control Panel at a secure entry point…")
    emp_door1 = EmployRecord(
        employ_id=f"DoorControl-{str(uuid.uuid4())[:8]}",
        organization_id=crit_company_name,
        organization_unit_id="Security Dept",
        employ_type_id=None,
        employ_data_block={"door": "203A", "installDate": "2025-04-01"},
        employ_component_event_links=[recv_panel_link, ],
        employ_supplemental_links=None,
    )
    emp_door1_link = client_crit.post_traceability_record(emp_door1)
    st.caption(f"{emp_door1.primary_name_id} {emp_door1_link.resource_link}")
    records.append(RecordLocationPair(record=emp_door1, link=emp_door1_link))
    st.json(requests.get(emp_door1_link.resource_link).json(), expanded=False)

    return records


def populate_sample_data_additional_example(
        client_elect: ApiClient,
        client_optech: ApiClient,
        client_crit: ApiClient
) -> List[RecordLocationPair]:
    st.markdown("""
      <style>
      .colored-square-micro {
          margin-top: 10px;
          margin-right: 1em;
          corner-radius: 5px;
          width: 30px;
          height: 30px;
          background-color: green;
          float:left;
      }
      </style>
      """, unsafe_allow_html=True)
    st.markdown("<div class='colored-square-micro'></div><h3>Starting with Microelectronics ecosystem</h3>",
                unsafe_allow_html=True)

    st.write("Creating raw wafers at RawInc...")
    records: List[RecordLocationPair] = []

    raw_ore_make = MakeRecord(
        product_id="Raw ore sample, batch 1234",
        organization_id="RawInc", )
    raw_ore_link = client_elect.post_traceability_record(raw_ore_make)
    st.caption(f"{raw_ore_make.primary_name_id} {raw_ore_link.resource_link}")
    records.append(RecordLocationPair(record=raw_ore_make, link=raw_ore_link))

    # Raw silicon wafer material
    raw_cSi_asy = AssembleRecord(
        assemble_id="Raw c-Si, batch 1234",
        organization_id="RawInc",
        assemble_component_event_links=[raw_ore_link]
    )
    raw_cSi_link = client_elect.post_traceability_record(raw_cSi_asy)
    st.caption(f"{raw_cSi_asy.primary_name_id} {raw_cSi_link.resource_link}")
    records.append(RecordLocationPair(record=raw_cSi_asy, link=raw_cSi_link))

    # Ship raw material to Acme
    st.write("Shipping to Acme Wafer, Inc")
    ship_raw1 = ShipRecord(
        ship_id=f"Ship raw matl to Acme Wafer, Inc: {raw_cSi_asy.primary_name_id}",
        ship_component_event_link=raw_cSi_link,
        ship_type_id="shipment",
        ship_data_block=ShipmentDataBlock(
            agent="UPS",
            tracking=str(uuid.uuid4())[:12],
            destination=Address(
                recipient="John Doe",
                street="123 Main St",
                city="Normalville",
                state="CO",
                zip="80918",
                country="USA"
            )
        ).model_dump(by_alias=True),
    )
    ship_raw1_link = client_elect.post_traceability_record(ship_raw1)
    st.caption(f"{ship_raw1.primary_name_id} {ship_raw1_link.resource_link}")
    records.append(RecordLocationPair(record=ship_raw1, link=ship_raw1_link))
    #
    # ship2 = ShipRecord(
    #     ship_id=f"Ship raw matl to Acme: {raw_ore_make.primary_name_id}",
    #     ship_component_event_link=raw_ore_link,
    #     ship_type_id="shipment",
    #     ship_data_block={
    #         "shippingAgent": "UPS",
    #         "trackingNumber": "8248379qr8ewr9qew",
    #         "shippingDate": (datetime.now() - timedelta(days=-3)).isoformat(),
    #         "toAddress": {
    #             "street1": "123 Main St",
    #             "city": "Normalville",
    #             "state": "CO",
    #             "zip": 80918,
    #             "country": "USA"
    #         }
    #     }
    # )
    # ship2_link =  client.post_traceability_record(ship2)
    # st.caption(f"{ship2.primary_name_id} {ship2_link.resource_link}")
    # records.append(RecordLocationPair(record=ship2, link=ship2_link))

    # Pretend we received these shipment links and got the data from there
    st.write("Acme Wafer, Inc received shipment links and is verifying contents...")
    ship1_rcv: ShipRecord = client_elect.fetch_from_traceability_link(ship_raw1_link)
    ship1_rcv_item = client_elect.fetch_from_traceability_link(ship1_rcv.ship_component_event_link)
    st.caption(f"\tVerified package contained {ship1_rcv_item.primary_name_id} "
               f"from {ship1_rcv_item.organization_id}")

    recv1 = ReceiveRecord(
        receive_id=f"Received raw materials: {ship1_rcv_item.primary_name_id}",
        receive_event_link=ship_raw1_link,
        receive_type_id="shipment",
        receive_data_block=ship1_rcv.data_block,
    )
    recv1_link = client_elect.post_traceability_record(recv1)
    st.caption(f"{recv1.primary_name_id} {recv1_link.resource_link}")
    records.append(RecordLocationPair(record=recv1, link=recv1_link))

    # Make some wafers
    st.write("Acme Wafer, Inc is making some wafers from the raw material just received")
    wafer1 = AssembleRecord(
        assemble_id=f"Wafer-3000-{str(uuid.uuid4())[:8]}",
        organization_id="ACME Wafer, Inc",
        organization_unit_id="Chip Division",
        assemble_type_id="wafer",
        assemble_data_block=WaferDataBlock(material="c-Si", size=350, units="mm").model_dump(by_alias=True),
        assemble_component_event_links=[recv1_link, ],
        assemble_supplemental_links=None,
    )
    wafer1_link = client_elect.post_traceability_record(wafer1)
    st.caption(f"{wafer1.primary_name_id} {wafer1_link.resource_link}")
    records.append(RecordLocationPair(record=wafer1, link=wafer1_link))

    st.write("Acme Wafer, Inc is making some chips from the wafers they made")
    wafer2 = AssembleRecord(
        assemble_id=f"Wafer-4000-{str(uuid.uuid4())[:8]}",
        organization_id="ACME Wafer, Inc",
        organization_unit_id="Chip Division",
        assemble_type_id="wafer",
        assemble_data_block=WaferDataBlock(material="c-Si", size=450, units="mm").model_dump(by_alias=True),
        assemble_component_event_links=[recv1_link, ],
        assemble_supplemental_links=None,
    )
    # wafer2_link =  client.post_traceability_record(wafer2)
    # st.caption(f"{wafer2.primary_name_id} {wafer2_link.resource_link}")
    # records.append(RecordLocationPair(record=wafer2, link=wafer2_link))
    #

    # Now ACME takes a wafer and makes some chips
    chip1 = AssembleRecord(
        assemble_id=f"Chip-{str(uuid.uuid4())[:8]}",
        organization_id="ACME Wafer, Inc",
        organization_unit_id="Chip Division",
        assemble_type_id="chip",
        assemble_data_block=ChipDataBlock(arch="arm64", speed=1.2, units="ghz").model_dump(by_alias=True),
        assemble_component_event_links=[wafer1_link, ],
        assemble_supplemental_links=None,
    )
    chip1_link = client_elect.post_traceability_record(chip1)
    st.caption(f"{chip1.primary_name_id} {chip1_link.resource_link}")
    records.append(RecordLocationPair(record=chip1, link=chip1_link))

    # ACME will ship their chip to a manufacturer
    st.write("Shipping chip from ACME Wafer, Inc to Gadgets, Inc")
    ship_chip1 = ShipRecord(
        ship_id=f"Ship chip to Gadgets, Inc: {chip1.primary_name_id}",
        ship_component_event_link=chip1_link,
        ship_type_id="shipment",
        ship_data_block=ShipmentDataBlock(
            agent="UPS",
            tracking=str(uuid.uuid4())[:12],
            destination=Address(
                recipient="Michael Smith",
                street="123 Gadget Lane",
                city="Austin",
                state="TX",
                zip="73301",
                country="USA"
            )
        ).model_dump(by_alias=True),
    )
    ship_chip1_link = client_elect.post_traceability_record(ship_chip1)
    st.caption(f"{ship_chip1.primary_name_id} {ship_chip1_link.resource_link}")
    records.append(RecordLocationPair(record=ship_chip1, link=ship_chip1_link))

    st.markdown("""
      <style>
      .colored-square-optech {
          margin-top: 10px;
          margin-right: 1em;
          corner-radius: 5px;
          width: 30px;
          height: 30px;
          background-color: blue;
          float:left;
      }
      </style>
      """, unsafe_allow_html=True)
    st.markdown("<div class='colored-square-optech'></div><h3>Switching to Operational Techology ecosystem</h3>",
                unsafe_allow_html=True)

    # Pretend Gadget Inc received these shipment links and got the data from there
    st.write("Gadgets, Inc received shipment link and is verifying contents...")
    ship_chip1_rcv: ShipRecord = client_elect.fetch_from_traceability_link(ship_chip1_link)
    ship_chip1_rcv_item = client_optech.fetch_from_traceability_link(ship_chip1_rcv.ship_component_event_link)
    st.caption(f"\tVerified package contained {ship_chip1_rcv_item.primary_name_id} "
               f"from {ship_chip1_rcv_item.organization_id}")

    recv_chip1 = ReceiveRecord(
        receive_id=f"Received chip: {ship_chip1_rcv_item.primary_name_id}",
        receive_event_link=ship_chip1_link,
        receive_type_id="shipment",
        receive_data_block=ship_chip1_rcv.data_block,
    )
    recv_chip1_link = client_optech.post_traceability_record(recv_chip1)
    st.caption(f"{recv_chip1.primary_name_id} {recv_chip1_link.resource_link}")
    records.append(RecordLocationPair(record=recv_chip1, link=recv_chip1_link))

    # Gadget Inc makes a door access panel
    st.write("Gadgets, Inc makes a door access control panel")
    door1 = AssembleRecord(
        assemble_id=f"DoorAccess-1401-{str(uuid.uuid4())[:8]}",
        organization_id="Gadgets, Inc",
        organization_unit_id="Security Division",
        assemble_type_id=None,
        assemble_data_block={},
        assemble_component_event_links=[recv_chip1_link, ],
        assemble_supplemental_links=None,
    )
    door1_link = client_optech.post_traceability_record(door1)
    st.caption(f"{door1.primary_name_id} {door1_link.resource_link}")
    records.append(RecordLocationPair(record=door1, link=door1_link))

    # Gadget ships door access to water treatment plan
    st.write("Gadgets, Inc ships door access control panel to Municipal Water Treatment Plan")
    ship_door1 = ShipRecord(
        ship_id=f"Ship door control to water plan: {door1.primary_name_id}",
        ship_component_event_link=door1_link,
        ship_type_id="shipment",
        ship_data_block=ShipmentDataBlock(
            agent="FedEx",
            tracking=str(uuid.uuid4())[:12],
            destination=Address(
                recipient="Evan Jones",
                street="9876 County Rd 12",
                city="Cody",
                state="WY",
                zip="82414",
                country="USA"
            )
        ).model_dump(by_alias=True),
    )
    ship_door1_link = client_optech.post_traceability_record(ship_door1)
    st.caption(f"{ship_door1.primary_name_id} {ship_door1_link.resource_link}")
    records.append(RecordLocationPair(record=ship_door1, link=ship_door1_link))

    st.markdown("""
      <style>
      .colored-square-crit {
          margin-top: 10px;
          margin-right: 1em;
          corner-radius: 5px;
          width: 30px;
          height: 30px;
          background-color: red;
          float:left;
      }
      </style>
      """, unsafe_allow_html=True)
    st.markdown("<div class='colored-square-crit'></div><h3>Switching to Critical Infrastructure ecosystem</h3>",
                unsafe_allow_html=True)

    # Pretend water plant received these shipment links and got the data from there
    st.write("Municipal Water Treatment Plant received shipment link and is verifying contents...")
    ship_door1_rcv: ShipRecord = client_optech.fetch_from_traceability_link(ship_door1_link)
    ship_door1_rcv_item = client_crit.fetch_from_traceability_link(ship_door1_rcv.ship_component_event_link)
    st.caption(f"\tVerified package contained {ship_door1_rcv_item.primary_name_id} "
               f"from {ship_door1_rcv_item.organization_id}")

    recv_door1 = ReceiveRecord(
        receive_id=f"Received door panel: {ship_door1_rcv_item.primary_name_id}",
        receive_event_link=ship_door1_link,
        receive_type_id="shipment",
        receive_data_block=ship_door1_rcv.data_block,
    )
    recv_door1_link = client_crit.post_traceability_record(recv_door1)
    st.caption(f"{recv_door1.primary_name_id} {recv_door1_link.resource_link}")
    records.append(RecordLocationPair(record=recv_door1, link=recv_door1_link))

    # Water Plant employs the door
    emp_door1 = EmployRecord(
        employ_id=f"DoorControl-{str(uuid.uuid4())[:8]}",
        organization_id="Municipal Water Treatment Plan",
        organization_unit_id="Security",
        employ_type_id=None,
        employ_data_block={"door": "203A", "installDate": "2025-04-01"},
        employ_component_event_links=[recv_door1_link, ],
        employ_supplemental_links=None,
    )
    emp_door1_link = client_crit.post_traceability_record(emp_door1)
    st.caption(f"{emp_door1.primary_name_id} {emp_door1_link.resource_link}")
    records.append(RecordLocationPair(record=emp_door1, link=emp_door1_link))

    return records


# def launch_populate():
#     asyncio.get_event_loop().run_until_complete(run())
#     # asyncio.get_event_loop().call_soon_threadsafe(run)


if __name__ == "__main__":
    # asyncio.run(run())
    run()
