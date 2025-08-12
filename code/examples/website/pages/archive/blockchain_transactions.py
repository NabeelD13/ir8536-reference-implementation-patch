# -*- coding: utf-8 -*-
"""
View any arbitrary transaction in the blockchain.
"""
import asyncio
from datetime import datetime, timezone
from typing import List

import streamlit as st
from yarl import URL

import nistblockchain
from mitreblockchain.client.httpclient import RecordLocation, TendermintHttpClient
from mitreblockchain.dates import relative_time, date_to_z
from mitreblockchain.utils import proto_decode
from nistblockchain.types_nist_pb2 import TraceabilityRecord
from mitreblockchain.types_mitre_pb2 import Transaction, AddObject
# from webfastapi.fastapp import create_hyperlink_for_record_location
from python_frontend.pages.archive.flow import recursive_format


async def run():
    st.set_page_config(page_title="Transactions")

    # Option 1: Displaying Single Transaction
    if "tx" in st.query_params:
        st.header("Inspect Transaction")
        await render_transaction(tx_hash=st.query_params.tx)
    else:
        await handle_default_transaction_page()


async def render_transaction(tx_hash: str = None) -> None:
    # Retrieve transaction from blockchain
    rest_client = TendermintHttpClient()
    rest_client.add_protobuf_module(nistblockchain.types_nist_pb2)
    resp = await rest_client.get_transaction(tx_hash)
    if not resp.success or not resp.data:
        st.error(resp.error)
        return
    rec_loc: RecordLocation[Transaction] = resp.data
    tx: Transaction = resp.data.transaction

    # trace_link = create_hyperlink_for_record_location(rec_loc)
    # print(rec_loc)
    st.markdown(f"**Transaction Hash:**\n  - {tx_hash}\n  - [{tx_hash}]({make_tx_hash_link(tx_hash)})")
    # st.markdown(f"**Traceability Link:**\n  - {trace_link}")

    # print(rec_loc.event_strings)
    # print(rec_loc)

    st.subheader("Transaction")
    st.markdown(recursive_format(tx), unsafe_allow_html=True)

    # Extract object within
    if tx.dataType == "AddObject":
        add_msg: AddObject = proto_decode(cls=tx.dataType, data=tx.dataBytes)
        obj = proto_decode(cls=add_msg.objectType, data=add_msg.objectBytes)

        # Should be a Traceability Record
        if isinstance(obj, TraceabilityRecord):
            trace_rec: TraceabilityRecord = obj
            # st.write(recursive_format(trace_rec))

            st.subheader("Traceability Record")
            st.markdown(recursive_format(trace_rec), unsafe_allow_html=True)
        #     df = pd.DataFrame(
        #         columns=["col1", "col2"],
        #         data=[
        #             ["Record ID", trace_rec.recordId],
        #             ["Event Occurrence", date_to_z(trace_rec.eventOccurrenceTimestamp.ToDatetime())],
        #             ["", relative_time(
        #                 trace_rec.eventOccurrenceTimestamp.ToDatetime().replace(tzinfo=timezone.utc))],
        #             ["Event Recorded", date_to_z(trace_rec.eventRecordedTimestamp.ToDatetime())],
        #             ["", relative_time(
        #                 trace_rec.eventRecordedTimestamp.ToDatetime().replace(tzinfo=timezone.utc))],
        #             ["Organization ID", trace_rec.organizationId],
        #             ["Organization Unit ID", trace_rec.organizationUnitId],
        #         ]
        #     )
        #     st.dataframe(df,
        #                  column_config={
        #                      "col1": st.column_config.Column(label=""),
        #                      "col2": st.column_config.Column(label="Traceability Record Data")
        #                  },
        #                  hide_index=True,
        #                  height=(len(df) + 1) * 35 + 3)
        #
        #     # MakeRecord
        #     if trace_rec.eventType == EventType.Make:
        #         mk = trace_rec.make
        #         df = pd.DataFrame(
        #             columns=["col1", "col2"],
        #         )
        #         df.loc[len(df)] = ["Product ID", mk.productId]
        #         df.loc[len(df)] = ["Make Type ID", mk.makeTypeId]
        #         df.loc[len(df)] = ["Make Meta Block", mk.makeDataBlock]
        #         for k, v in mk.makeDataBlock.items():
        #             df.loc[len(df)] = [f" - Meta: {k}", v]
        #
        #         st.dataframe(df,
        #                      column_config={
        #                          "col1": st.column_config.Column(label=""),
        #                          "col2": st.column_config.Column(label="Make Record Data")
        #                      },
        #                      hide_index=True,
        #                      height=(len(df) + 1) * 35 + 3)
        #
        #     # AssembleRecord
        #     elif trace_rec.eventType == EventType.Assemble:
        #         asy = trace_rec.assemble
        #         df = pd.DataFrame(
        #             columns=["col1", "col2"],
        #             data=[
        #                 ["Assembly ID", asy.assemblyId],
        #                 ["Assembly Type ID", asy.assemblyTypeId],
        #             ]
        #         )
        #         st.dataframe(df,
        #                      column_config={
        #                          "col1": st.column_config.Column(label=""),
        #                          "col2": st.column_config.Column(label="Assembly Record Data")
        #                      },
        #                      hide_index=True,
        #                      height=(len(df) + 1) * 35 + 3)
        #         st.write(f"Components ({len(asy.assemblyComponentEventLinks)})")
        #         _comp_num = 0
        #         for _link in asy.assemblyComponentEventLinks:
        #             _comp_num += 1
        #             st.write(f"Component {_comp_num}")
        #             if _link.resourceLink == "loopback:":
        #                 _tx_hash = _link.parameterBlock.get("txHash")
        #                 if _tx_hash:
        #                     await render_transaction(tx_hash=_tx_hash)
        #             # st.code(_link)
        #
        #         st.code(asy)
        #
        #     elif trace_rec.eventType == EventType.Ship:
        #         st.code(f"Ship\n{trace_rec.ship}")
        #
        #     elif trace_rec.eventType == EventType.Employ:
        #         st.code(f"Employ\n{trace_rec.employ}")
        #
        #     elif trace_rec.eventType == EventType.Receive:
        #         st.code(f"Receive\n{trace_rec.receive}")
        # else:
        #     st.code(f"{add_msg.objectType}\n{obj}", language="yaml")
    else:
        st.error(f"Unhandled transaction type: {tx.dataType}")


async def handle_default_transaction_page():
    st.header("Transactions")
    rest_client = TendermintHttpClient()
    rest_client.add_protobuf_module(nistblockchain.types_nist_pb2)  # So it knows how to decode

    # async for resp in rest_client.iterate_Account_transactions():
    async for resp in rest_client.iterate_AddObject_transactions():
        record_location: RecordLocation = resp.data
        added_obj = record_location.record
        rec_dt: datetime = record_location.transaction.timestamp.ToDatetime()
        # if rec_dt.tzinfo is None:
        rec_dt = rec_dt.replace(tzinfo=timezone.utc)

        with st.expander(f"{added_obj.__class__.__name__} {relative_time(rec_dt)} ({date_to_z(rec_dt)})"):
            await render_transaction(tx_hash=record_location.tx_hash.hex().upper())


def make_tx_hash_link(tx_hash_str: str) -> str:
    url = URL(f"/transactions?tx={tx_hash_str}")
    return str(url)



async def load_traceability_records(event_type:str=None) -> List[RecordLocation[TraceabilityRecord]]:
    rest_client = TendermintHttpClient()
    rest_client.add_protobuf_module(nistblockchain.types_nist_pb2)  # So it knows how to decode
    records: List[RecordLocation[TraceabilityRecord]] = []

    if event_type:
        query = f"TraceabilityRecord.eventType='{event_type}'"
    else:
        query = "AddObject.objectType='TraceabilityRecord'"
    print(query)
    async for resp in rest_client.iterate_tx_search(query=query):
        if resp.success:
            records.append(resp.data)

    return records

#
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
    asyncio.run(run())
