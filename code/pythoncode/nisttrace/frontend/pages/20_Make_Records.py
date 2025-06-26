# -*- coding: utf-8 -*-
"""
List and create MakeRecords

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import logging
from hashlib import sha256
from typing import Dict, Tuple

import pandas as pd
import streamlit as st

from nisttrace.pydantic_models import MakeRecord, TraceabilityLink, TraceabilityRecord
from nisttrace.frontend.ecosystems import show_choose_ecosystem_widget

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


def run():
    st.set_page_config(page_title="Make Records")
    st.header("MakeRecords Already in Blockchain")

    selected_ecosystem, eclient = show_choose_ecosystem_widget()
    if not selected_ecosystem or not eclient:
        return
    else:
        try:
            eclient.fetch_info()
        except Exception as ex:
            st.error(ex)
            return

    # Load all make records
    rec_locs = eclient.fetch_all_records(event_types="make")
    st.code(rec_locs)
    # if response.errors:
    #     for e in response.errors:
    #         st.code(e)

    # rec_locs: List[RecordLocationPair[MakeRecordData]] = await API_CLIENT.fetch_make_records()
    records_df = pd.DataFrame(columns=[
        "traceLink",
        "recordId", "organizationId", "organizationUnitId",  # TraceabilityRecord
        "productId", "makeTypeId", "makeDataBlock",  # MakeRecord
    ])

    # Show the records in a table
    for _loc in rec_locs:
        # Start extracting fields
        _make_rec: MakeRecord = _loc.record
        _link: TraceabilityLink = _loc.link
        meta_block_pairs = dict(_make_rec.make_data_block)

        data_fmt = ", ".join(f"{k}={v}" for k, v in meta_block_pairs.items())
        records_df.loc[len(records_df)] = {
            "traceLink": _link.resource_link,
            "recordId": _make_rec.record_id,
            "organizationId": _make_rec.organization_id,
            "organizationUnitId": _make_rec.organization_unit_id,
            "productId": _make_rec.product_id,
            "makeTypeId": _make_rec.make_type_id,
            "makeDataBlock": data_fmt if meta_block_pairs else ""}

    event = st.dataframe(records_df,
                         use_container_width=True,
                         column_config={
                             "recordId": st.column_config.Column(
                                 "Record ID",
                                 width="small",
                             ),
                             # "txHash": st.column_config.LinkColumn(
                             #     "Tx Hash",
                             #     help="Transaction hash points uniquely to the MakeRecord",
                             #     width="small",
                             #     display_text=r"/transactions\?tx=(.*)",
                             # ),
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
        rec_loc = rec_locs[index]
        make_rec = rec_loc.record
        st.link_button(label=f"View permanent json record: {rec_locs[index].link.resource_link}",
                       url=rec_locs[index].link.resource_link)
        st.json(make_rec.model_dump_json(), expanded=True)

    # make_type_id_defs = await eclient.fetch_data_block_definitions()  # Get all types
    # make_type_id_val = st.radio("Select Make Type ID (determines keys used by Data Block)",
    #                             options=make_type_id_defs.keys(), )

    # Form for creating a new account
    st.header("Create a new MakeRecord")
    if True:
        # Fields from Traceability Record
        with st.expander(label="Traceability Record Fields", expanded=True):
            # trace_rec_id = st.text_input("Record ID", placeholder="Globally Unique Record ID", value=str(uuid.uuid4()))
            trace_org_id = st.text_input("Organization ID", placeholder="Organization ID")
            trace_org_unit_id = st.text_input("Organization Unit ID", placeholder="Organization Unit ID")

        # Fields from MakeRecord
        with st.expander(label="Make Record Fields", expanded=True):
            product_id_val = st.text_input("Product ID", placeholder="Product ID")
            # make_type_id_val = st.text_input("Make Type ID (determines keys used by Data Block)",
            #                                  placeholder="Make Type ID")

            # # Make types, look them up
            make_type_id_defs = eclient.fetch_data_block_definitions()  # Get all types
            make_type_options = list(make_type_id_defs.keys())
            make_type_options.append("NA")
            make_type_id_val = st.radio("Select Make Type ID (determines keys used by Data Block)",
                                        options=make_type_options, )
            field_names = list(make_type_id_defs.get(make_type_id_val, {}).get("properties", {}).keys())
            meta_block = st.text_area(
                f"Data Block (keys determined by Make Type ID = {make_type_id_val})",
                placeholder="key1=value1\nkey2=value2",
                value="\n".join(f"{f}=" for f in field_names if f != "dataBlockTypeId"),
            )
            meta_block_pairs = {}
            for line in meta_block.splitlines():
                fields = line.split("=", maxsplit=1)
                if len(fields) == 2:
                    meta_block_pairs[fields[0].strip()] = fields[1].strip()
                else:
                    print(f"Ignoring metablock line: {line}")

            form = st.form("make_record_form")

        # known_accounts = await load_user_accounts()
        # known_accounts = {k: v for k, v in known_accounts.items() if v.private_signing_key_bytes}
        # selected_user_id = st.selectbox("User that is creating this record", known_accounts.keys())
        # selected_user_acct_keys = known_accounts.get(selected_user_id)

        # Every form must have a submit button.
        # if selected_user_acct_keys:
        if True:
            submitted = form.form_submit_button("Submit")
            if submitted:
                make_rec = MakeRecord(
                    organization_id=trace_org_id,
                    organization_unit_id=trace_org_unit_id,

                    product_id=product_id_val,
                    make_type_id=make_type_id_val,
                    make_data_block=meta_block_pairs,
                    make_supplemental_links=[]
                )
                try:
                    new_trace_link = eclient.post_traceability_record(make_rec)
                    print(type(new_trace_link), new_trace_link)
                    # st.code(new_trace_link)

                    st.link_button(label=f"See your new record: {new_trace_link.resource_link}",
                                   url=new_trace_link.resource_link)
                except Exception as ex:
                    st.write(f"Error with pydantic version: {ex}")


def create_make_record(
        record_id: str,
        organization_id: str,
        organization_unit_id: str,

        product_id: str,
        make_type_id: str,
        make_data_block: Dict[str, str],

        # user_acct_keys: AccountKeys,
) -> Tuple[TraceabilityRecord, TraceabilityLink]:  # Record and tx hash
    # client = TendermintHttpClient()

    # Step 2: Make Record
    input_record = MakeRecord(
        productId=product_id,
        makeTypeId=make_type_id,
    )
    if make_data_block:
        for k, v in make_data_block.items():
            input_record.makeDataBlock[k] = v

    # Step 1: Traceability Record
    trace_record = TraceabilityRecord(
        recordId=record_id,
        organizationId=organization_id,
        organizationUnitId=organization_unit_id,
        eventType="make",
        make=input_record,
    )
    trace_record.eventOccurrenceTimestamp.GetCurrentTime()
    trace_record.eventRecordedTimestamp.GetCurrentTime()

    # Step 3: Put MakeRecord inside TraceabilityRecord
    # trace_record.make = input_record

    resp = client.add_object(trace_record,
                                   user_id=user_acct_keys.user_id,
                                   priv_key=user_acct_keys.private_signing_key_bytes)
    if not resp.success:
        raise RuntimeError(f"Could not add to blockchain: {resp.error} ({input_record})")

    # We create a URL-type string that could be used to reference blockchain records
    uri1 = BlockchainUri.from_tx(blockchain_id="nist",
                                 tx_hash=resp.tx_hash_bytes,
                                 params={"makeRecordFor": input_record.productId})
    print(input_record)
    print(uri1)

    permanent_record_bytes = make_permanent_record(trace_record)
    permanent_record_hash = sha256(permanent_record_bytes).digest().hex().upper()
    trace_link = TraceabilityLink(resourceLink=f"http://localhost:8000/record/{permanent_record_hash}")

    return trace_record, trace_link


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
#
#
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
#
#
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


# def launch_make():
#     asyncio.get_event_loop().run_until_complete(run())
#     # asyncio.get_event_loop().call_soon_threadsafe(run)


if __name__ == "__main__":
    # asyncio.run(run())
    run()
