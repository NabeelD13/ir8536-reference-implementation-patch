# README for `code/ecosystem/`

## Ecosystem Backend API in Python

This directory has two reference implementations of a 
backend ecosystem API, each of which launches through 
the [`app.py`](app.py) script.

- [`app.py`](app.py)
  - [`router_text_based.py`](router_text_based.py)
  - [`router_couchdb_based.py`](router_couchdb_based.py)

Each uses the same HTTP endpoints to make it easy to swap them out.
During development and experimentation, you may find the text file-based
version to be easier to work with. That version writes JSON files to disk
and uses a simple naming convention to help retrieve data based on hash values.

For instructions on installing and running the code, see
the [`README.md`](../README.md#developer-setup) file that is in
the [`code/`](..) directory.

# NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.