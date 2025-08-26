# -*- coding: utf-8 -*-
"""
Populate Records from the example in the document.


NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import logging
import uuid
from typing import List, Tuple

import requests
import streamlit as st

from api_client import ApiClient, EcoMeta
from app import menu
from datablocktypes.chip_datablock import ChipDataBlock
from datablocktypes.ship_datablock import Address
from datablocktypes.ship_datablock import ShipmentDataBlock
from ecosystem_models import RecordLocationPair, MakeRecord, ShipRecord, ReceiveRecord, \
    AssembleRecord, EmployRecord
from ecosystems import show_all_ecosystem_widget
from graph import show_graph

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)
for hush in ("PIL", "urllib3", "sqlitedict", "spaceutils", "astrostandards"):
    logging.getLogger(hush).setLevel(logging.WARNING)


def run():
    st.set_page_config(page_title="Populate Records")
    menu()
    st.header("Populate Records")

    eco_clients = show_all_ecosystem_widget()
    eco_clients_online: List[Tuple[EcoMeta, ApiClient]] = [c for c in eco_clients if c[1].check_online()]

    client_micro = None
    client_optech = None
    client_crit = None

    # Need to find which client to use for each of populating data
    for _eco, _client in eco_clients_online:
        if "icro" in _eco.name:
            client_micro = _client
        elif "perational" in _eco.name:
            client_optech = _client
        elif "ritical" in _eco.name:
            client_crit = _client

    # If any were blank, then see if we can grab at least *some* eco system to use for demo
    if client_micro is None:
        client_micro = next(iter(eco_clients_online), (None, None))[1]
    if client_optech is None:
        client_optech = next(iter(eco_clients_online), (None, None))[1]
    if client_crit is None:
        client_crit = next(iter(eco_clients_online), (None, None))[1]

    if client_micro is None or client_optech is None or client_crit is None:
        st.warning("Could not load all the ecosystems")
        st.code(client_micro)
        st.code(client_optech)
        st.code(client_crit)
        st.stop()

    # Populate!
    records = None
    go_doc = st.button("Populate Manufacturing Value Chain Example")
    if go_doc and not records:
        records = populate_sample_data_figure_1(client_elect=client_micro,
                                                client_optech=client_optech,
                                                client_crit=client_crit)

    if records:
        st.session_state.added_records = records
    if "added_records" in st.session_state:
        selected_rec_loc = show_graph(st.session_state.added_records)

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


if __name__ == "__main__":
    run()
