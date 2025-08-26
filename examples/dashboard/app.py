# -*- coding: utf-8 -*-
"""
This is the main web page for the Traceability Demo

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import argparse
import logging

import streamlit as st

logger = logging.getLogger(__name__)

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"


def main():
    st.set_page_config(page_title="NIST Traceability Demo", layout="wide")

    # Load any ecosystems that came in on the command line
    st.session_state.command_line_ecosystems = parse_args().eco
    st.switch_page("pages/view_records.py")


def menu():
    with st.sidebar:
        st.page_link(page="pages/view_records.py", label="View Records")
        st.page_link(page="pages/populate_records.py", label="Populate Records")
        # st.page_link(page="pages/inactive_manual_records.py", label="Manual Records")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--eco", type=str, nargs="*",
                        help="Add an ecosystem using its API base URL.")
    args = parser.parse_args()

    # It appears that streamlit strips multiple (nargs=*) arguments and leaves
    # only the last one, so if there's only one eco arg, we'll see if we can
    # split it based on commas, and we'll consider that OK too.
    if args.eco and len(args.eco) == 1:
        args.eco = args.eco[0].split(",")
    else:
        args.eco = []

    return args


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    main()
