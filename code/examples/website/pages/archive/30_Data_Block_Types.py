# -*- coding: utf-8 -*-
"""
For managing data block types and definitions -- goes across ecosystems.


NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

import datamodel_code_generator
# import datamodel_code_generator
import pandas as pd
import streamlit as st

from nisttrace.api_client import ApiClient
# from webfastapi.api_client import ApiClient
from nisttrace.frontend.ecosystems import show_choose_ecosystem_widget

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


def run():
    st.set_page_config(page_title="Data Block Example Definitions")
    st.header("Data Block Example Definitions")
    st.caption("Defining data block fields for record type id pairings.")
    st.write("In this demo, all the ecosystems will display the same set of data block definitions.")

    selected_ecosystem, eclient = show_choose_ecosystem_widget()
    if not selected_ecosystem or not eclient:
        return
    else:
        try:
            eclient.fetch_info()
        except Exception as ex:
            st.error(ex)
            return

    display_block_definitions(eclient)


def display_block_definitions(eclient: ApiClient):
    defs = eclient.fetch_data_block_definitions()  # Get all types
    # st.json(defs,expanded=True)
    table_data = [{
        "name": d_name,
        "fields": ", ".join(d_def["properties"].keys()),
        "def": d_def
    } for d_name, d_def in defs.items()]

    df = pd.DataFrame(table_data)

    event = st.dataframe(df,
                         use_container_width=True,
                         hide_index=True,
                         column_order=["name", "fields"],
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
    filtered_df = df.iloc[rows]
    for index, row in filtered_df.iterrows():
        d_def = row["def"]

        tab_json, tab_python = st.tabs(["View as JSON Schema", "View as Python Code"])
        with tab_json:
            st.json(d_def, expanded=True)
        with tab_python:
            # Show as Python code that could be copied and pasted into a project
            with TemporaryDirectory() as temporary_directory_name:
                temporary_directory = Path(temporary_directory_name)
                output = Path(temporary_directory / 'model.py')
                datamodel_code_generator.generate(
                    json.dumps(d_def),
                    input_file_type=datamodel_code_generator.InputFileType.JsonSchema,
                    input_filename="example.json",
                    output=output,
                    # set up the output model types
                    output_model_type=datamodel_code_generator.DataModelType.PydanticV2BaseModel,
                )
                model: str = output.read_text()
            st.code(model, language='python')


# def launch_data_block():
#     asyncio.get_event_loop().run_until_complete(run())
#     # asyncio.get_event_loop().call_soon_threadsafe(run)


if __name__ == "__main__":
    # asyncio.run(run())
    run()
