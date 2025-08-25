# -*- coding: utf-8 -*-
"""
Some helper functions for loading and displaying
ecosystems based on the backend in this project.

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
from typing import Dict, Optional, Tuple, List, Iterable

import pandas as pd
import streamlit as st

from api_client import EcoMeta, ApiClient
from ecosystem_models import RecordLocationPair

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


# def run():
#     st.set_page_config(page_title="Ecosystems")
#
#     st.header("Ecosystems")
#     st.caption("Information about the ecosystems we know about.")
#
#     handle_default_page()


# def handle_default_page(eco_urls: list[str] = None):
#     # Step 1: Show ecosystem table
#     selected_ecosystem, eclient = show_choose_ecosystem_widget(eco_urls)
#
#     # Step 2: Display eco info
#     if selected_ecosystem:
#         rec_loc = part2_display_single_ecosystem(selected_ecosystem)
#         if rec_loc:
#             st.session_state.eclient = ApiClient(baseurl=selected_ecosystem.baseurl)
#             part3_display_single_record(rec_loc)


def show_choose_ecosystem_widget(
        show_add_ecosystem: bool = None,
        eco_urls: list[str] = None) -> Tuple[Optional[EcoMeta], Optional[ApiClient]]:
    """
    Lets users add ecosystems by adding the base url or port.
    Accepts a list of recommended ecosystems to try that we use when we're launching the Docker example
    with three ecosystems.
    """
    ecosystems = load_ecosystems()

    def _guess_eco_from_url(_url) -> Optional[EcoMeta]:
        """Try to load ecosystem data based on a base URL."""
        eco = EcoMeta(baseurl=_url)
        eclient = ApiClient(baseurl=eco.baseurl)
        try:
            eco.info = eclient.fetch_info()
        except Exception as ex:
            st.warning(f"Error connecting to {eclient.baseurl}: {ex} ({_url})")
        else:
            eco.name = eco.info.get("title")
        return eco

    # Try any ecosystems that were passed in as arguments
    if eco_urls:
        for _e_url in eco_urls:
            _eco = _guess_eco_from_url(_e_url)
            if _eco:
                ecosystems[_eco.name] = _eco
                save_ecosystems(ecosystems.values())

    # Make a text field where a user can add an ecosystem base URL.
    if show_add_ecosystem:
        with st.expander("If you need to register an ecosystem below, expand this section for options", expanded=False):
            eco_port = st.number_input(
                label="If registering an ecosystem (below) on localhost, e.g., "
                      "http://localhost:8501, enter the port number here, .e.g, '8501':",
                min_value=0, max_value=64 * 1024, placeholder=8301)
            eco_url = st.text_input(label="Alternately you could add a full base URL here:",
                                    placeholder="https://mylab.com:8301")
            base_url = None
            if eco_port:
                try:
                    _port = int(eco_port)
                    add_eco = f"http://localhost:{_port}"
                except ValueError:
                    ...
                base_url = add_eco
            if eco_url:
                base_url = eco_url
            if base_url:
                st.caption(f"Adding {base_url} …")
                eco = _guess_eco_from_url(base_url)
                if eco:
                    ecosystems[eco.name] = eco
                    save_ecosystems(ecosystems.values())

    # Show some stats about the selected ecosytem
    selected_ecosystem = part1_display_ecosystems(ecosystems)
    if selected_ecosystem:
        st.session_state.selected_ecosystem = selected_ecosystem
        eclient = ApiClient(baseurl=selected_ecosystem.baseurl)
        st.session_state.eclient = eclient
        return selected_ecosystem, eclient
    else:
        st.session_state.eclient = None
        st.session_state.selected_ecosystem = None
    return None, None


def show_all_ecosystem_widget() -> List[Tuple[EcoMeta, ApiClient]]:
    results: List[Tuple[EcoMeta, ApiClient]] = []

    ecosystems = load_ecosystems()
    part1_display_ecosystems(ecosystems, suppress_choice=True)
    for _eco in ecosystems.values():
        _client = ApiClient(baseurl=_eco.baseurl)
        results.append((_eco, _client))
    return results


def part1_display_ecosystems(ecosystems: Dict[str, EcoMeta], suppress_choice: bool = None) -> Optional[EcoMeta]:
    # Before we display the ecosystems, we're going to query them for information

    for _eco in ecosystems.values():
        _client = ApiClient(baseurl=_eco.baseurl)
        try:
            _eco.info = _client.fetch_info()
        except Exception as ex:
            logger.warning(f"Error connecting to {_eco.name} at {_eco.baseurl}: {ex}")

    # Build the data structure for the table
    table_data = []
    for e in ecosystems.values():
        row = {
            "online": ApiClient(baseurl=e.baseurl).check_online(),
            "name": e.name,
            "baseUrl": e.baseurl,
        }
        if e.info:
            for evt in ("make", "assemble", "ship", "receive", "employ"):
                row[f"{evt}"] = e.info.get("recordCounts", {}).get(evt)
                # print(row)
            row["description"] = e.info.get("description")
        else:
            logger.warning(f"No info for {e.name}")

        table_data.append(row)
    df = pd.DataFrame(table_data)
    column_config = {
        "baseUrl": st.column_config.LinkColumn(),
    }
    event = st.dataframe(df,
                         key="ecosystem_selection",
                         hide_index=True,
                         on_select='ignore' if suppress_choice else "rerun",
                         selection_mode=None if suppress_choice else 'single-row',
                         column_config=column_config,
                         )
    if not suppress_choice:
        rows = event.selection.rows
        filtered_df = df.iloc[rows]
        for index, row in filtered_df.iterrows():
            eco = EcoMeta(name=row["name"], baseurl=row["baseUrl"])
            return eco

#
# def part2_display_single_ecosystem(selected_ecosystem) -> Optional[RecordLocationPair]:
#     try:
#         info = ApiClient(baseurl=selected_ecosystem.baseurl).fetch_info()
#     except Exception as ex:
#         st.error(f"{selected_ecosystem.name} ecosystem's API ({selected_ecosystem.baseurl}) "
#                  f"does not seem to be responding: {ex}")
#         return
#     # with st.expander(f"Metadata about {selected_ecosystem.name}", expanded=False):
#     #     st.code(json.dumps(info, indent=2))
#
#     # Get all the records in the database
#     rec_locs = local_fetch_traceability_records(selected_ecosystem)
#
#     loc_by_record_id = {p.record.record_id: p for p in rec_locs}
#     df = pd.json_normalize([r.model_dump() for r in rec_locs])
#     df = pd.DataFrame([r.record.model_dump() for r in rec_locs])
#     if not df.empty:
#         df = df.sort_values(by='eventOccurrenceTimestamp')
#     column_config = {
#         "link.resource_link": st.column_config.LinkColumn(),
#     }
#     new_order = ['event_type'] + [col for col in df.columns if col != 'event_type']
#     # print(new_order)
#     st.write("Choose a record from the ecosystem:")
#     event = st.dataframe(
#         df,
#         hide_index=True,
#         column_order=new_order,
#         on_select="rerun",
#         selection_mode='single-row',
#         column_config=column_config,
#     )
#     rows = event.selection.rows
#     filtered_df = df.iloc[rows]
#     for index, row in filtered_df.iterrows():
#         loc = loc_by_record_id.get(row.get("recordId"))
#         return loc
#
#
# def part3_display_single_record(rec_loc: RecordLocationPair):
#
#     tab1, tab2 = st.tabs([f"View *{rec_loc.record.event_type}* Record", "View Traceability Link"])
#     with tab1:
#         st.json(json.loads(rec_loc.record.model_dump_json(by_alias=True)), expanded=True)
#         st.link_button(label=f"View *{rec_loc.record.event_type}* record in another tab",
#                        url=rec_loc.link.resource_link)
#     with tab2:
#         st.json(json.loads(rec_loc.link.model_dump_json(by_alias=True)), expanded=True)
#
#
#     # Display Traceability link table
#     if rec_loc.record.event_type in ("assemble", "ship", "receive", "employ"):
#         st.write("Traceability Links:")
#         links = rec_loc.record.component_event_links
#         df = pd.DataFrame(pd.json_normalize(data=[l.model_dump() for l in links]))
#         st.dataframe(df,
#                      use_container_width=True,
#                      hide_index=True,
#                      column_config={
#                          "resource_link": st.column_config.LinkColumn(),
#                      })
#
#     # Display External link table
#     st.write("Supplemental Links:")
#     links = rec_loc.record.supplemental_links
#     df = pd.DataFrame(pd.json_normalize(data=[l.model_dump() for l in links]))
#     st.dataframe(df,
#                  use_container_width=True,
#                  hide_index=True,
#                  column_config={
#                      "resource_link": st.column_config.LinkColumn(),
#                  })
#
#
# def local_fetch_traceability_records(eco: EcoMeta,
#                                      event_type: str = None
#                                      ) -> List[RecordLocationPair]:
#     api_client = ApiClient(baseurl=eco.baseurl)
#     resp = api_client.fetch_all_records(event_type)
#     return resp


def load_ecosystems() -> Dict[str, EcoMeta]:
    try:
        with open("ecosystems_cache.json", "r") as f:
            data = json.load(f)
            ecos = [EcoMeta(**x) for x in data]
    except Exception as ex:
        logger.warning(f"Could not open ecosystems_cache.json: {ex}")
        ecos = []

    # Fetch info for each ecosystem
    for e in ecos:
        try:
            _client = ApiClient(baseurl=e.baseurl)
            _info = _client.fetch_info()
            e.info = _info
        except Exception as ex:
            logger.warning(f"Could not connect to {e.baseurl}: {ex}")

    return {e.name: e for e in ecos}


def save_ecosystems(ecos: Iterable[EcoMeta]):
    with open('ecosystems_cache.json', 'w') as f:
        json.dump([e.model_dump() for e in ecos], f, indent=2)


# if __name__ == "__main__":
#     run()
