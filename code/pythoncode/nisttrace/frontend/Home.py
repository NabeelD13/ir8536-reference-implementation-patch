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

import streamlit as st

from nisttrace.api_client import ApiClient
from nisttrace.frontend import ecosystems

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


def run():
    st.set_page_config(page_title="NIST Traceability Demo", layout="wide")

    st.header("NIST Traceability Demo")
    st.subheader("Ecosystems")
    ecosystems.handle_default_page()


    st.write("Testing Area:")
    api_client = ApiClient()
    _hash = st.text_input("Enter a hash value")
    if _hash:
        rec_loc = api_client.fetch_record(_hash)
        # st.json(rec_loc.model_dump_json(),expanded=True)
        st.json(json.loads(rec_loc.model_dump_json(by_alias=True)), expanded=True)



if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    run()
