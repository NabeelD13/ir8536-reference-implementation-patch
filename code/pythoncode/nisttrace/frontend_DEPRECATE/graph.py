# -*- coding: utf-8 -*-
"""
View any arbitrary transaction in the blockchain.

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import logging
from typing import List, Tuple, Optional

import streamlit as st
from streamlit_agraph import agraph, Node, Edge, Config

from nisttrace.api_client import ApiClient
from nisttrace.ecosystem_models import  RecordLocationPair, TraceabilityRecord
from nisttrace.frontend.ecosystems import show_choose_ecosystem_widget

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


async def page():
    st.set_page_config(page_title="Graph of Objects")
    st.caption("Using streamlit-agraph package")

    # Option 1: Displaying Single Transaction
    # if "tx" in st.query_params:
    #     st.header("Inspect Transaction")
    #     await create_node(tx_hash=st.query_params.tx)
    # else:
    await handle_default_page()


async def handle_default_page():
    selected_ecosystem, eclient = await show_choose_ecosystem_widget()
    if not selected_ecosystem or not eclient:
        return
    else:
        try:
            await eclient.fetch_info()
        except Exception as ex:
            st.error(ex)
            return
        if selected_ecosystem != st.session_state.get("previous_ecosystem"):
            st.session_state.flow_state = None
            st.session_state.previous_ecosystem = selected_ecosystem

    nodes = []
    edges = []
    resp: FetchRecordsResponse = await eclient.fetch_traceability_records()
    await show_graph(resp.rec_loc_pairs, client=eclient)


def show_graph(records: List[RecordLocationPair], client: ApiClient) -> Optional[RecordLocationPair]:
    """Given a list of traceability records, track down all components and make a graph"""

    nodes = []
    edges = []

    # _nodes, _edges = await create_node(record_location=records[-1])
    # nodes.extend(_nodes)
    # edges.extend(_edges)

    for _rec_loc in records:
        _nodes, _edges = create_node(record_location=_rec_loc)
        nodes.extend(_nodes)
        edges.extend(_edges)

    config = Config(width=750,
                    height=950,
                    directed=True,
                    physics=True,
                    hierarchical=True,
                    # **kwargs
                    )

    # Remove duplicate nodes by id
    nodes = list({n.id: n for n in nodes}.values())

    selected_node = agraph(nodes=nodes,
                           edges=edges,
                           config=config)

    if selected_node:
        for n in nodes:
            if n.id == selected_node:
                rec_loc = RecordLocationPair.model_validate_json(n.record_location_json)
                return rec_loc


def create_node(record_location: RecordLocationPair = None) -> Tuple[List[Node], List[Edge]]:
    color_lookup = {
        "make": "green",
        "assemble": "blue",
        "ship": "brown",
        "receive": "brown",
        "employ": "#c154c1",

        "micro": "green",  # After I edited my /etc/hosts file
        "optech": "blue",
        "crit": "red",
        ":8001": "green",  # Just based on 127.0.0.1:8001....
        ":8002": "blue",
        ":8003": "red",
    }

    nodes: List[Node] = []
    edges: List[Edge] = []

    color_based_on_ecosystem = True
    color = None
    if color_based_on_ecosystem:
        for k, v in color_lookup.items():
            if k in record_location.link.resource_link:
                color = v
                logger.debug(f"Using color {color} for item {record_location.record.primary_name_id} "
                             f"{str(record_location.link.resource_link)[:24]}...")
    else:
        color = color_lookup.get(record_location.record.event_type, "yellow")

    nodes.append(Node(
        id=record_location.link.resource_hash,
        label=f"{record_location.record.event_type}\n{record_location.record.primary_name_id}".replace(":", "\n"),
        color=color,
        link=record_location.link.resource_link,
        record_location_json=record_location.model_dump_json(),
    ))
    api_client = ApiClient()
    # Go into each item within
    links = record_location.record.component_event_links
    if links:
        for _trac_link in record_location.record.component_event_links:
            _rec: TraceabilityRecord =  api_client.fetch_from_traceability_link(_trac_link)
            if _rec:
                _edge = Edge(
                    source=_trac_link.resource_hash,
                    target=record_location.link.resource_hash,
                )
                edges.append(_edge)
                _n, _e =  create_node(RecordLocationPair(record=_rec, link=_trac_link))
                nodes.extend(_n)
                edges.extend(_e)

    return nodes, edges


# async def create_node(record_location: RecordLocationPair = None) -> Tuple[List[Node], List[Edge]]:
#     nodes = []
#     edges = []
#     # Retrieve object data
#     # trace_rec: TraceabilityRecord = record_location.record
#     trace_rec = record_location.record
#
#     if trace_rec.event_type.lower() == "make":
#         _nodes, _edges = await create_make_node(record_location)
#         nodes.extend(_nodes)
#         edges.extend(_edges)
#
#     elif trace_rec.event_type.lower() == "assemble":
#         _nodes, _edges = await create_assemble_node(record_location)
#         nodes.extend(_nodes)
#         edges.extend(_edges)
#
#     return nodes, edges

#
# async def create_make_node(record_location: RecordLocationPair) -> Tuple[List[Node], List[Edge]]:
#     assert record_location.record.event_type == "make"
#     mak = record_location.record
#     return [Node(
#         id=record_location.link.resource_hash,
#         label=f"{mak.product_id}",
#     )], []
#
#
# async def create_assemble_node(record_location: RecordLocationPair) -> Tuple[List[Node], List[Edge]]:
#     assert record_location.record.event_type == "assemble"
#     # trac: TraceabilityRecord = record_location.record
#     asy: AssembleRecord = record_location.record
#     nodes: List[Node] = []
#     edges: List[Edge] = []
#     nodes.append(Node(
#         id=record_location.link.resource_hash,
#         label=f"{asy.assemble_id}",
#         color="green",
#     ))
#     api_client = ApiClient()
#     # Go into each item within
#     for _trac_link in asy.assemble_component_event_links:
#         _rec: TraceabilityRecord = await api_client.fetch_from_traceability_link(_trac_link)
#         if _rec:
#             _edge = Edge(
#                 source=_trac_link.resource_hash,
#                 target=record_location.link.resource_hash,
#             )
#             edges.append(_edge)
#             _n, _e = await create_node(RecordLocationPair(record=_rec, link=_trac_link))
#             nodes.extend(_n)
#             edges.extend(_e)
#
#     return nodes, edges


if __name__ == "__main__":
    # asyncio.run(page())
    page()
