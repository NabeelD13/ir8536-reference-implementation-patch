# -*- coding: utf-8 -*-
"""
List and create MakeRecords
"""
import asyncio
from typing import List

import pandas as pd
import streamlit as st

from webfastapi.data import TraceabilityLink, RecordLocationPair, MakeRecord, AssembleRecord
# from nistblockchain.types_nist_pb2 import TraceabilityRecord, AssembleRecord, \
#     TraceabilityLink
from python_frontend.ecosystems import show_choose_ecosystem_widget
from python_frontend.graph import show_graph


# async def load_assemble_records() -> List[RecordLocation[TraceabilityRecord]]:
#     return await load_traceability_records(event_type="assemble")
#     # rest_client = TendermintHttpClient()
#     # rest_client.add_protobuf_module(nistblockchain.types_nist_pb2)  # So it knows how to decode
#     # records: List[Tuple[TraceabilityRecord, str]] = []
#     # query = f"TraceabilityRecord.eventType='{EventType.Assemble}'"
#     # async for resp in rest_client.iterate_tx_search(query=query):
#     #     if resp.success:
#     #         records.append((resp.data.record, resp.data.tx_hash_str))
#     #
#     # return records


async def page():

    st.set_page_config(page_title="Assemble Records")
    st.header("AssembleRecords Already in Blockchain")


    selected_ecosystem, eclient = await show_choose_ecosystem_widget()
    if not selected_ecosystem or not eclient:
        return
    else:
        try:
            await eclient.fetch_info()
        except Exception as ex:
            st.error(ex)
            return


    # st.link_button(label="View All Assemble Records as JSON",
    #                url="http://localhost:8000"+API_CLIENT.url_for_fetch_records("assemble"))

    # Load all assemble records
    response = await eclient.fetch_traceability_records(event_type="assemble")
    if response.errors:
        for e in response.errors:
            st.code(e)

    records_df = pd.DataFrame(columns=[
        # "txHash",
        "traceLink",
        "organizationId", "organizationUnitId",  # TraceabilityRecord
        "assemblyId", "assemblyTypeId", "assembleDataBlock", "componentLinks"  # AssembleRecord
    ])
    # print(trace_locs)

    # Show the records in a table
    for _loc in response.rec_loc_pairs:
        # _tx_hash_str = _trace_loc.tx_hash_str
        # _trace_rec = _trace_loc.record
        _asy_rec:AssembleRecord = _loc.record
        _link: TraceabilityLink = _loc.link
        meta_block_pairs = dict(_asy_rec.assemble_data_block)

        data_fmt = ", ".join(f"{k}={v}" for k, v in meta_block_pairs.items())
        # print(_make_rec, meta_block_pairs)
        records_df.loc[len(records_df)] = {
            # "txHash": make_tx_hash_link(_tx_hash_str),
            "traceLink": _link.resource_link,
            "organizationId": _asy_rec.organization_id,
            "organizationUnitId": _asy_rec.organization_unit_id,
            "assemblyId": _asy_rec.assemble_id,
            "assemblyTypeId": _asy_rec.assemble_type_id,
            "assembleDataBlock": data_fmt if meta_block_pairs else ""}

    event=st.dataframe(records_df,
                 use_container_width=True,
                 column_config={
                     "txHash": st.column_config.LinkColumn(
                         "Tx Hash",
                         help="Transaction hash points uniquely to the AssembleRecord",
                         width="small",
                         display_text=r"/transactions\?tx=(.*)"
                     ),
                     "traceLink": st.column_config.LinkColumn(
                         "Trace Link",
                         help="Permanent traceability link",
                         width="small",
                         display_text=r".*/fetch/(.*)"
                     )
                 },
                 on_select="rerun",
                 selection_mode='single-row',
                 )
    rows = event.selection.rows
    filtered_df = records_df.iloc[rows]
    for index, row in filtered_df.iterrows():
        rec_loc = response.rec_loc_pairs[index]
        make_rec = rec_loc.record
        st.link_button(label=f"See permanent json record: {rec_loc.link.resource_link}",
                       url=rec_loc.link.resource_link)
        st.json(make_rec.model_dump_json(), expanded=True)
        await show_graph(records=[rec_loc], client=eclient)

    # Form for creating a new account
    st.header("Create a new AssembleRecord")
    with st.form("assemble_record_form"):
        # Fields from Traceability Record
        with st.expander(label="Traceability Record Fields", expanded=True):
            trace_org_id = st.text_input("Organization ID", placeholder="Organization ID")
            trace_org_unit_id = st.text_input("Organization Unit ID", placeholder="Organization Unit ID")

        # Fields from AssembleRecord
        with st.expander(label="Assemble Record Fields", expanded=True):
            asy_id_val = st.text_input("Assembly ID", placeholder="Assembly ID")
            asy_type_id_val = st.text_input("Assembly Type ID", placeholder="Assembly Type ID")

            meta_block = st.text_area(
                "Data Block (keys determined by Assembly Type ID)",
                placeholder="key1=value1\nkey2=value2"
            )
            meta_block_pairs = {}
            for line in meta_block.splitlines():
                fields = line.split("=", maxsplit=1)
                if len(fields) == 2:
                    meta_block_pairs[fields[0].strip()] = fields[1].strip()
                else:
                    print(f"Ignoring metablock line: {line}")

        # Component items
        component_locs:List[RecordLocationPair] = []
        with st.expander(label="Include the following components", expanded=True):
            with st.spinner("Fetching all make and assemble records..."):
                resp_all = await eclient.fetch_traceability_records()
            st.write(f"Number of records: {len(resp_all.rec_loc_pairs):,}")

            def _make_check(_loc: RecordLocationPair):
                if _loc.record.event_type.lower() == "make":
                    _mak: MakeRecord = _loc.record
                    _label = (f"Make: {_mak.product_id}, "
                              f"{_mak.make_type_id}, "
                              f"{_mak.make_data_block}")
                    _key = _loc.link.resource_hash
                    return st.checkbox(label=_label, key=_key)
                elif _loc.record.event_type.lower() == "assemble":
                    _asy: AssembleRecord = _loc.record
                    _label = (f"Assembly: {_asy.assemble_id}, "
                              f"{_asy.assemble_type_id}, "
                              f"{_asy.assemble_data_block}")
                    _key = _loc.link.resource_hash
                    return st.checkbox(label=_label, key=_key)
                else:
                    st.caption("UNHANDLED " + str(_loc))

            for loc in resp_all.rec_loc_pairs:
                if _make_check(loc):
                    component_locs.append(loc)
                else:
                    # st.caption("not including" + str(loc))
                    pass

            st.markdown("** Assemble record includes the following:***")
            for loc in component_locs:
                st.markdown(f"- [{loc.record.primary_name_id}]({loc.link.resource_link})")
                # st.markdown(f"  -- {loc.link.resource_link}")
        #
        # # User account
        # known_accounts = await load_user_accounts()
        # known_accounts = {k: v for k, v in known_accounts.items() if v.private_signing_key_bytes}
        # selected_user_id = st.selectbox("User that is creating this record", known_accounts.keys())
        # selected_user_acct_keys = known_accounts.get(selected_user_id)

        # Every form must have a submit button.
        # if selected_user_acct_keys:
        if True:
            submitted = st.form_submit_button("Submit")
            if submitted:
                asy_rec = AssembleRecord(
                    # event_occurrence_timestamp=utcnow(),
                    # event_recorded_timestamp=utcnow(),
                    organization_id=trace_org_id,
                    organization_unit_id=trace_org_unit_id,

                    assemble_id=asy_id_val,
                    assemble_type_id=asy_type_id_val,
                    assemble_data_block=meta_block_pairs,
                    assemble_supplemental_links=[],
                    assemble_component_event_links=[x.link for x in component_locs],
                )
                try:
                    new_trace_link = await eclient.post_traceability_record(asy_rec)
                    print(type(new_trace_link), new_trace_link)
                    st.code(new_trace_link)
                    st.link_button(label="See as JSON",url=new_trace_link.resource_link)
                except Exception as ex:
                    st.write(f"Error with pydantic version: {ex}")


                #
                # # Make component links
                # component_links = [_l.link for _l in component_locs]
                #
                # new_rec = await create_assemble_record(
                #     organization_id=trace_org_id,
                #     organization_unit_id=trace_org_unit_id,
                #     assembly_id=asy_id_val,
                #     assembly_type_id=asy_type_id_val,
                #     meta_data_block=meta_block_pairs,
                #     # user_acct_keys=selected_user_acct_keys,
                #     components=component_links
                # )
                # st.write("AssemblyRecord added:")
                # st.code(new_rec)


# def make_tx_hash_link(tx_hash_str: str) -> str:
#     url = URL(f"/transactions?tx={tx_hash_str}")
#     return str(url)


# async def create_assemble_record(
#         organization_id: str,
#         organization_unit_id: str,
#
#         assembly_id: str,
#         assembly_type_id: str,
#         meta_data_block: Dict[str, str],
#
#         user_acct_keys: AccountKeys,
#         # components: List[RecordLocation[TraceabilityRecord]] = None,
#         components: List[TraceabilityLink] = None
# ) -> AssembleRecord:
#     client = TendermintHttpClient()
#
#     # Step 2: AssembleRecord
#     record = AssembleRecord(
#         assemblyId=assembly_id,
#         assemblyTypeId=assembly_type_id,
#         assemblyComponentEventLinks=components,
#     )
#     if meta_data_block:
#         for k, v in meta_data_block.items():
#             record.assembleDataBlock[k] = v
#
#     # Step 1: Traceability Record
#     trace_record = TraceabilityRecord(
#         recordId=str(uuid.uuid4()),
#         organizationId=organization_id,
#         organizationUnitId=organization_unit_id,
#         eventType="assemble",
#         assemble=record,
#     )
#     trace_record.eventOccurrenceTimestamp.GetCurrentTime()
#     trace_record.eventRecordedTimestamp.GetCurrentTime()
#
#     resp = await client.add_object(trace_record,
#                                    user_id=user_acct_keys.user_id,
#                                    priv_key=user_acct_keys.private_signing_key_bytes)
#     if not resp.success:
#         raise RuntimeError(f"Could not add to blockchain: {resp.error} ({record})")
#
#     # We create a URL-type string that could be used to reference blockchain records
#     uri1 = BlockchainUri.from_tx(blockchain_id="nist",
#                                  tx_hash=resp.tx_hash_bytes,
#                                  params={"makeRecordFor": record.assemblyId})
#     print(record)
#     print(uri1)
#
#     return record


# def repr_message(msg: Message) -> str:
#     _repr = f"{msg.DESCRIPTOR.name}("
#     pairs = {}
#
#     for f in msg.DESCRIPTOR.fields:
#         key = f.name
#         value = msg.__getattribute__(f.name)
#         if isinstance(value, message.Message):
#             value = repr_message(value)
#         pairs[key] = __format(value)
#
#     _repr += ", ".join(f"{k}={v}" for k, v in pairs.items())
#     _repr += ")"
#     return _repr


# def repr_event(event: Event, indent_char: str = None, start_indent: int = None) -> str:
#     """
#
#
#     Events have a type and then attributes, but unlike a proper dictionary,
#     the attributes can be duplicated, so in the simple case you have something like:
#     tx.hash = FFEAC6B5DA9...
#     where the Event type is "tx", the attribute key is "hash" and the value is the hash.
#     You could also conceivably have your own custom events in a Node subclass that
#     might generate output below like so:
#     Flag...
#         .Colors=Red
#         .Colors=White
#         .Colors=Blue
#     Flag...
#         .Elements=Stars
#         .Elements=Stripes
#     In which case the Event type is "Flag" and there are three "Color" attributes
#     with three different values. It's a little different than what you might expect
#     where you might expect a dictionary of events to look like this:
#     { "Flag": {
#           "Colors": ["Red", "White", "Blue"],
#           "Elements": ["Stars", "Stripes"]
#           }
#     }
#     """
#     indent_char = indent_char or "\t"
#     start_indent = start_indent or 0
#     evt_type = event.type
#
#     if len(event.attributes) == 0:
#         return f"{indent_char * start_indent}{evt_type} has no attributes associated with it."
#
#     elif len(event.attributes) == 1:
#         # In the simplest case there is a single attribute so we'll print it simple: tx.hash=ABCD...
#         attr = event.attributes[0]
#         return f"{indent_char * start_indent}{event.type}.{__format(attr.key)}={__format(attr.value)}"
#
#     elif len(event.attributes) > 1:
#         # If we have multiple attributes, then we'll use multiple lines like so:
#         # Flag...
#         #     .Colors=Red
#         #     .Colors=White
#         #
#         # and so forth,
#         repr_str = f"{indent_char * start_indent}{event.type}..."
#         for attr in event.attributes:
#             repr_str += f"\n{indent_char * (start_indent + 1)}.{__format(attr.key)}={__format(attr.value)}"
#         return repr_str


# def __format(value, max_length: int = None) -> str:
#     max_length = max(3, max_length if max_length is not None else 50)
#
#     # if isinstance(value, bytes):
#     #     try:
#     #         # Can we turn it into simple text?
#     #         pre_val = value
#     #         value = value.decode('utf-8')
#     #         if len(value) < len(pre_val):
#     #             value = pre_val
#     #     except (UnicodeDecodeError, AttributeError):
#     #         # Nope, leave as bytes
#     #         ...
#
#     if isinstance(value, str):
#         value = value.replace("\n", "\\n")
#
#     value = str(value)
#
#     if len(value) > max_length:
#         value = f"{value[:max_length - 3]}..."
#
#     return value


if __name__ == "__main__":
    asyncio.run(page())
