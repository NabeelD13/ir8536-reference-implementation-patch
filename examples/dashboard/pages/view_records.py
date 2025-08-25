# -*- coding: utf-8 -*-
"""
This is the main web page for the Traceability Demo

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
from typing import Optional

import pandas as pd
import streamlit as st

import ecosystems
import graph
from api_client import ApiClient, EcoMeta
from app import menu
from ecosystem_models import RecordLocationPair

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


def main():
    st.set_page_config(page_title="NIST Traceability Demo", layout="wide")
    menu()

    st.header("NIST Traceability Demo")
    st.subheader("View Records")

    selected_ecosystem, _eclient = ecosystems.show_choose_ecosystem_widget(
        show_add_ecosystem=True,
        eco_urls=st.session_state.get("command_line_ecosystems", []), )

    # Step 2: Display eco info
    if selected_ecosystem:

        # Give option to "forget" ecosystem
        if st.button(f"Forget ecosystem *{selected_ecosystem.name}*"):
            all_ecos = ecosystems.load_ecosystems()
            if selected_ecosystem.name in all_ecos:
                del all_ecos[selected_ecosystem.name]
                ecosystems.save_ecosystems(all_ecos.values())
            st.rerun()

        rec_loc = part2_display_single_ecosystem(selected_ecosystem)
        if rec_loc:
            st.session_state.eclient = ApiClient(baseurl=selected_ecosystem.baseurl)
            part3_display_single_record(rec_loc)

            st.write(f"View traceability graph of this *{rec_loc.record.event_type}* record:")
            graph.show_graph(records=[rec_loc])


def part2_display_single_ecosystem(selected_ecosystem) -> Optional[RecordLocationPair]:
    try:
        _info = ApiClient(baseurl=selected_ecosystem.baseurl).fetch_info()
    except Exception as ex:
        st.error(f"{selected_ecosystem.name} ecosystem's API ({selected_ecosystem.baseurl}) "
                 f"does not seem to be responding: {ex}")
        return

    # Get all the records in the database
    rec_locs = local_fetch_traceability_records(selected_ecosystem)

    loc_by_record_id = {p.record.record_id: p for p in rec_locs}
    df = pd.json_normalize([r.model_dump() for r in rec_locs])
    df = pd.DataFrame([r.record.model_dump() for r in rec_locs])
    if not df.empty:
        df = df.sort_values(by='eventOccurrenceTimestamp')
    column_config = {
        "link.resource_link": st.column_config.LinkColumn(),
    }
    new_order = ['event_type'] + [col for col in df.columns if col != 'event_type']
    # print(new_order)
    st.write("Choose a record from the ecosystem:")
    event = st.dataframe(
        df,
        hide_index=True,
        column_order=new_order,
        on_select="rerun",
        selection_mode='single-row',
        column_config=column_config,
    )
    rows = event.selection.rows
    filtered_df = df.iloc[rows]
    for index, row in filtered_df.iterrows():
        loc = loc_by_record_id.get(row.get("recordId"))
        return loc


def part3_display_single_record(rec_loc: RecordLocationPair):
    tab1, tab2 = st.tabs([f"View *{rec_loc.record.event_type}* Record", "View Traceability Link"])
    with tab1:
        st.json(json.loads(rec_loc.record.model_dump_json(by_alias=True)), expanded=True)
        st.link_button(label=f"View *{rec_loc.record.event_type}* record in another tab",
                       url=rec_loc.link.resource_link)
    with tab2:
        st.json(json.loads(rec_loc.link.model_dump_json(by_alias=True)), expanded=True)

    # Display Traceability link table
    if rec_loc.record.event_type in ("assemble", "ship", "receive", "employ"):
        st.write(f"Traceability Links in this *{rec_loc.record.event_type}* record:")
        links = rec_loc.record.component_event_links
        df = pd.DataFrame(pd.json_normalize(data=[l.model_dump() for l in links]))
        st.dataframe(df,
                     use_container_width=True,
                     hide_index=True,
                     column_config={
                         "resource_link": st.column_config.LinkColumn(),
                     })

    # Display External link table
    st.write(f"Supplemental Links in this *{rec_loc.record.event_type}* record:")
    links = rec_loc.record.supplemental_links
    df = pd.DataFrame(pd.json_normalize(data=[l.model_dump() for l in links]))
    st.dataframe(df,
                 use_container_width=True,
                 hide_index=True,
                 column_config={
                     "resource_link": st.column_config.LinkColumn(),
                 })


def local_fetch_traceability_records(eco: EcoMeta,
                                     event_type: str = None
                                     ) -> list[RecordLocationPair]:
    api_client = ApiClient(baseurl=eco.baseurl)
    resp = api_client.fetch_all_records(event_type)
    return resp


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    main()
