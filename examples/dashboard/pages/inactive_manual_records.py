# -*- coding: utf-8 -*-
"""
List and create MakeRecords

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging

import pandas as pd
import streamlit as st

from app import menu
from ecosystems import show_choose_ecosystem_widget
from ecosystem_models import MakeRecord, TraceabilityLink

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


def page():
    st.set_page_config(page_title="Make Records")
    menu()
    st.header("Make Records Already in Ecosystem")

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
    st.write(f"Number of 'make' records: {len(rec_locs):,}")

    records_df = pd.DataFrame(columns=[
        "traceLink",
        "recordId", "organizationId", "organizationUnitId",  # TraceabilityRecord
        "productId", "makeTypeId", "makeDataBlock",  # MakeRecord
    ])

    # Show the records in a table
    for _loc in rec_locs:
        # Start extracting fields
        _make_rec: MakeRecord = _loc.record
        if not isinstance(_make_rec, MakeRecord):
            print()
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
        st.json(json.loads(make_rec.model_dump_json(by_alias=True)), expanded=True)

    # Form for creating a new account
    st.header("Create a new MakeRecord")
    if True:
        # Fields from Traceability Record
        with st.expander(label="Traceability Record Fields", expanded=True):
            trace_org_id = st.text_input("Organization ID", placeholder="Organization ID")
            trace_org_unit_id = st.text_input("Organization Unit ID", placeholder="Organization Unit ID")

        # Fields from MakeRecord
        with st.expander(label="Make Record Fields", expanded=True):
            product_id_val = st.text_input("Product ID", placeholder="Product ID")

            # # Make types, look them up
            make_type_id_defs = eclient.fetch_data_block_definitions(event_type="make")  # Get all types
            if "error" in make_type_id_defs:
                logger.warning(make_type_id_defs["error"])
                make_type_id_defs = {}
            make_type_options = list(make_type_id_defs.keys())
            make_type_options.append("NA")
            make_type_id_val = st.radio("Select Make Type ID (determines keys used by Data Block)",
                                        options=make_type_options, )
            selected_data_block_defn = make_type_id_defs.get(make_type_id_val)
            field_names = list(selected_data_block_defn.properties.keys()) if selected_data_block_defn else []
            meta_block = st.text_area(
                f"Data Block (keys determined by Make Type ID = {make_type_id_val})",
                placeholder="key1=value1\nkey2=value2",
                value="\n".join(f"{f}=" for f in field_names),
            )
            meta_block_pairs = {}
            for line in meta_block.splitlines():
                fields = line.split("=", maxsplit=1)
                if len(fields) == 2:
                    field_name, field_value = fields
                    field_name = field_name.strip()
                    field_value = field_value.strip()
                    field_def = selected_data_block_defn.properties.get(field_name)
                    if field_def and field_def.type == "number":
                        try:
                            field_value = int(field_value)
                        except ValueError:
                            try:
                                field_value = float(field_value)
                            except ValueError:
                                pass
                    meta_block_pairs[field_name] = field_value
                else:
                    print(f"Ignoring metablock line: {line}")

            form = st.form("make_record_form")

        # Every form must have a submit button.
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


if __name__ == "__main__":
    page()
