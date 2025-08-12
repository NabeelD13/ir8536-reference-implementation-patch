# -*- coding: utf-8 -*-
"""
View any arbitrary transaction in the blockchain.
"""
import asyncio
import logging
import uuid
from typing import List, Tuple, Optional, Dict

import streamlit as st
from streamlit_flow import StreamlitFlowNode, StreamlitFlowState, StreamlitFlowEdge, streamlit_flow
from streamlit_flow.layouts import ForceLayout
from yarl import URL

from nistblockchain.types_nist_pb2 import TraceabilityRecord
from webfastapi.api_client import ApiClient
from webfastapi.data import EventTypeMapping, FetchRecordsResponse, RecordLocationPair, TraceabilityRecord, \
    MakeRecord, AssembleRecord
from python_frontend.ecosystems import show_choose_ecosystem_widget

logger = logging.getLogger(__name__)


async def page():
    st.set_page_config(page_title="Flow of Objects")
    st.caption("Using package streamlit-flow-component")

    # Option 1: Displaying Single Transaction
    # if "tx" in st.query_params:
    #     st.header("Inspect Record")
    #     await create_node(tx_hash=st.query_params.tx)
    # else:
    await handle_default_page(expand_tx=st.query_params.get("tx"))


async def handle_default_page(expand_tx: str = None):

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

    nodes: List[StreamlitFlowNode] = []
    edges: List[StreamlitFlowEdge] = []

    if "flow_state" not in st.session_state or st.session_state.flow_state is None:
        for event_type in EventTypeMapping.keys():
            resp: FetchRecordsResponse = await eclient.fetch_traceability_records(event_type=event_type)
            for _rec_loc in resp.rec_loc_pairs:
                _nodes, _edges = await create_node(record_location=_rec_loc)
                nodes.extend(_nodes)
                edges.extend(_edges)

        nodes.append(StreamlitFlowNode(
            id=str(uuid.uuid4()),
            pos=(0, 0),
            data={"content": "Green: AssembleRecord"}))
        nodes.append(StreamlitFlowNode(
            id=str(uuid.uuid4()),
            pos=(0, 0),
            data={"content": "Blue: MakeRecord"}))

        # Remove duplicate nodes by id
        nodes = list({n.id: n for n in nodes}.values())
        state = StreamlitFlowState(nodes=nodes, edges=edges)
        st.session_state.flow_state = state
    else:
        state = st.session_state.flow_state

    streamlit_flow('mykey',
                   state,
                   layout=ForceLayout(),
                   fit_view=True, height=1000)


async def create_node(record_location: RecordLocationPair,
                      expanded: bool = None) -> Tuple[List[StreamlitFlowNode], List[StreamlitFlowEdge]]:
    nodes = []
    edges = []
    # Retrieve object data
    trace_rec: TraceabilityRecord = record_location.record

    if trace_rec.event_type.lower() == "make":
        _nodes, _edges = await create_make_node(record_location, expanded=expanded)
        nodes.extend(_nodes)
        edges.extend(_edges)

    elif trace_rec.event_type.lower == "assemble":
        _nodes, _edges = await create_assemble_node(record_location, expanded=expanded)
        nodes.extend(_nodes)
        edges.extend(_edges)

    return nodes, edges


async def create_make_node(
        record_location: RecordLocationPair,
        expanded: bool = None) -> Tuple[List[StreamlitFlowNode], List[StreamlitFlowEdge]]:
    assert record_location.record.event_type.lower() == "make"
    # trac: TraceabilityRecord = record_location.record
    mak: MakeRecord = record_location.record
    # print(markdown_message(trac))
    return [StreamlitFlowNode(
        id=record_location.link.resource_hash,
        pos=(0, 0),
        style={"text-align": "left",
               "font-size": "larger",
               "margin": "0"},
        data={"content": f"""<b>Make: {mak.product_id}</b>
<details {'open' if expanded else ''}>
<summary>Details</summary>
<pre>
{recursive_format(mak)}</pre>
</details"""},
        # node_type='output',
        # source_position='bottom',
        # target_position='top'
    )], []


async def create_assemble_node(
        record_location: RecordLocationPair,
        expanded: bool = None) -> Tuple[List[StreamlitFlowNode], List[StreamlitFlowEdge]]:
    assert record_location.record.eventType.lower() == "assemble"
    # trac: TraceabilityRecord = record_location.record
    asy: AssembleRecord = record_location.record
    nodes: List[StreamlitFlowNode] = []
    edges: List[StreamlitFlowEdge] = []

    nodes.append(StreamlitFlowNode(
        id=record_location.link.resource_hash,
        pos=(0, 0),
        style={"text-align": "left",
               "font-size": "larger",
               "margin": "0"},
        data={"content": f"""<b>Assembly: {asy.assemble_id}</b>

<details {'open' if expanded else ''}>
<summary>Details</summary>
<pre>
{recursive_format(asy)}
</pre>
</details"""},
    ))
    api_client = ApiClient()
    # Go into each item within
    for _trac_link in asy.assemble_component_event_links:
        _rec: TraceabilityRecord = await api_client.fetch_from_traceability_link(_trac_link)
        # _rec_loc: RecordLocationPair = await fetch_traceability_link(_trac_link)
        if _rec:
            _edge = StreamlitFlowEdge(
                id=str(uuid.uuid4()),
                source=_trac_link.resource_hash,
                target=record_location.link.resource_hash,
                marker_start={
                    "type": "MarkerType.ArrowClosed",
                    "width": 20,
                    "height": 20,
                    "color": '#FF0072',
                },
                #     markerEnd=EdgeMarker
                #     {
                #     "type": MarkerType.ArrowClosed,
                #     "width": 20,
                #     "height": 20,
                #     "color": '#FF0072',
                # },
                # label= 'marker size and color',
                # style= {
                #     "strokeWidth": 2,
                #     "stroke": '#FF0072',
                # },
            )
            edges.append(_edge)
            _n, _e = await create_node(RecordLocationPair(record=_rec, link=_trac_link))
            nodes.extend(_n)
            edges.extend(_e)

    return nodes, edges


def recursive_format(obj) -> str:
    # Step 1: Special Formatting for some message types
    # - Timestamp

    if isinstance(obj, str):
        return obj

    # if isinstance(obj, Timestamp):
    #     return date_to_z(obj.ToDatetime())

    elif isinstance(obj, bytes):
        return f"{obj.hex().upper()[:8]}..."

    # elif isinstance(obj, FieldInfo):
    #     return ""

    key_value_items: Optional[Dict] = None
    text = ""
    if isinstance(obj, TraceabilityRecord):
        key_value_items = {k: recursive_format(v) for k, v in obj}

    elif isinstance(obj, dict):
        key_value_items = {k: recursive_format(v) for k, v in obj.items()}

    elif isinstance(obj, list):
        text = "<ol>"
        text += "".join(f"<li>{recursive_format(x)}</li>" for x in obj)
        text += "</ol>"
    else:
        text = str(obj)

    # Step 2: Default is to have a list of properties
    if key_value_items is not None:
        text = "<ul>"
        for _k, _v in dict(key_value_items).items():
            if _k == "txHash":
                key_value_items[_k] = f"<a href='/transactions?tx={_v}'>{_v[:8]}</a>..."
        text += "".join(f"<li>{k}: {recursive_format(v)}</li>" for k, v in key_value_items.items())
        text += "</ul>"

    return text
    #
    #
    # # Is it a map-type object (message, map, etc)?
    # key_value_items = None
    # if isinstance(obj, message.Message):
    #     key_value_items = {}
    #     for f in obj.DESCRIPTOR.fields:  # type: FieldDescriptor
    #         key = f.name
    #         value = getattr(obj, f.name)
    #
    #         if isinstance(obj, Transaction):
    #             # print("INSPECTING TRANSACTION", obj)
    #             if key not in ("userId", "timestamp"):
    #                 continue
    #
    #         if isinstance(obj, TraceabilityRecord):
    #             # if key == "eventType":
    #             #     value = EventType.Name(value)
    #             if any(key.lower() == _evt.lower() for _evt in ("make", "assemble", "ship", "receive", "employ")):
    #                 # This is one of the sub-records for Traceability Records
    #                 if key.lower() != obj.eventType.lower():
    #                     # It's not the right record - skip it
    #                     continue
    #
    #         # If it's a map, then display that recursively too
    #         elif (f.type == descriptor.FieldDescriptor.TYPE_MESSAGE
    #               and f.message_type.has_options
    #               and f.message_type.GetOptions().map_entry):
    #             value = recursive_format(dict(getattr(obj, f.name)))
    #
    #         elif f.label == FieldDescriptor.LABEL_REPEATED and getattr(obj, f.name):
    #             # print("REPEATED", f.name)
    #             value = recursive_format(list(getattr(obj, f.name)))
    #
    #         key_value_items[key] = recursive_format(value)
    #
    # elif isinstance(obj, dict):
    #     key_value_items = {k: recursive_format(v) for k, v in obj.items()}
    #
    # # Step 2: Default is to have a list of properties
    # if key_value_items is not None:
    #     text = "<ul>"
    #     for _k, _v in dict(key_value_items).items():
    #         if _k == "txHash":
    #             key_value_items[_k] = f"<a href='/transactions?tx={_v}'>{_v[:8]}</a>..."
    #     text += "".join(f"<li>{k}: {recursive_format(v)}</li>" for k, v in key_value_items.items())
    #     text += "</ul>"
    #
    #
    # elif isinstance(obj, list):
    #     text = "<ol>"
    #     text += "".join(f"<li>{recursive_format(x)}</li>" for x in obj)
    #     text += "</ol>"
    #
    #
    # else:
    #     text = obj
    #
    # return text


# async def fetch_traceability_link(trac_link: TraceabilityLink) -> Optional[RecordLocation[TraceabilityRecord]]:
#     if trac_link.resourceLink == "loopback:":
#         rest_client = TendermintHttpClient()
#         rest_client.add_protobuf_module(nistblockchain.types_nist_pb2)  # So it knows how to decode
#         resp = await rest_client.get_transaction(tx_hash=trac_link.parameterBlock.get("txHash"))
#         if resp.success:
#             return resp.data
#         else:
#             logger.warning(f"Failed to fetch traceability link: {trac_link}: {resp.error}")
#     else:
#         logger.warning(f"Unknown link type: {trac_link.resourceLink}")


def make_tx_hash_link(tx_hash_str: str) -> str:
    url = URL(f"/transactions?tx={tx_hash_str}")
    return str(url)


# async def load_traceability_records() -> List[RecordLocation[TraceabilityRecord]]:
#     rest_client = TendermintHttpClient()
#     rest_client.add_protobuf_module(nistblockchain.types_nist_pb2)
#
#     rec_loc_list: List[RecordLocation[TraceabilityRecord]] = []
#     async for resp in rest_client.iterate_AddObject_transactions(cls=TraceabilityRecord):
#         if resp.success:
#             rec_loc: RecordLocation[TraceabilityRecord] = resp.data
#             rec_loc_list.append(rec_loc)
#
#     return rec_loc_list


if __name__ == "__main__":
    asyncio.run(page())
