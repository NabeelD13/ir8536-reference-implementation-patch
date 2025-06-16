# Meta-Framework Reference Implementation

## Purpose and Maturity

This repository provides a reference implementation of the Meta-Framework for manufacturing supply chain traceability, as described in [NIST IR 8536](https://csrc.nist.gov/publications/detail/nistir/8536/draft). The implementation supports laboratory research, prototyping, and experimentation with traceability chain construction, event recording, and data validation across independently governed and heterogeneous data repositories. It is designed to be modular and configuration-driven, enabling easy customization of ecosystems, identity providers, and data flows.


> **Maturity Level:** Early-stage research artifact  
> This codebase is not production-grade software. It is intended for experimentation, community feedback, and demonstration of concepts from the Meta-Framework.

---

## Repository Contents

This repository includes:

- `/docs/source/` — Sphinx-based documentation and implementation guidance.
- `/specs/` — JSON Schemas, data model definitions, and traceability event structure mappings based on NIST IR 8536.
- `/code/` — Core implementation code for traceability record generation, linkage, and validation.
- `/config/` — Centralized configuration file (`ri_config.yaml`) used to define and customize ecosystems, IAM settings, and dashboard behavior.
- `/examples/` — Sample traceability records and metadata demonstrating end-to-end chain construction.
- `/tests/` — Validation scripts and test harnesses for verifying data model conformance.

---

## Installation and Technical Requirements

### Supported Operating Systems

- Ubuntu 22.04 LTS
- macOS 13+
- Windows 11 (via WSL2 or Docker)

Cross-platform support may vary depending on local vs. containerized deployment.

### Software Dependencies

- Python 3.10+
- Poetry or pip for dependency management
- `jsonschema` for schema validation
- `cryptography` for hashing and digital signatures

### Setup Instructions

```bash
# Clone the repository
git clone https://github.com/usnistgov/ir8536-reference-implementation.git
cd ir8536-reference-implementation

# (Option 1) Install via Poetry
poetry install

# (Option 2) Install via pip
pip install -r requirements.txt
```

---

## Contact Information

**Project Lead**: Michael Pease  
**Organization**: National Institute of Standards and Technology (NIST)  
**Division**: Engineering Laboratory – Systems Integration Division  
**Group**: Cybersecurity for Smart Manufacturing Systems  
**Email**: michael.pease@nist.gov  

---

## Related Materials

- 🔗 [NIST IR 8536 – Manufacturing Supply Chain Traceability](https://csrc.nist.gov/publications/detail/nistir/8536/draft)
- 🔗 [NCCoE Project Overview](https://www.nccoe.nist.gov/projects/manufacturing-supply-chain-traceability-using-blockchain-related-technologies)

Documentation and experimental guidance will be maintained under `/docs/` and may also be published to GitHub Pages.

---

## Citation Guidance

When referencing this repository or the Meta-Framework, please cite:

```
National Institute of Standards and Technology. (2024). Reference Implementation for Meta-Framework: Supply Chain Traceability (NIST IR 8536). https://github.com/usnistgov/ir8536-reference-implementation
```

A DOI will be provided once assigned.

---

## Licensing

This project is released under the NIST Public Domain License. See [LICENSE](LICENSE.md) for details.

If this repository includes third-party dependencies, their licensing terms will be documented in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).

---

## Repository Metadata

- Maintainers and code reviewers are listed in [`CODEOWNERS`](CODEOWNERS).
- Project metadata is available in [`CODEMETA.yaml`](CODEMETA.yaml), classifying this work under:
  - **Themes**: Manufacturing > Supply Chain
  - **Categories**: Simulation, Tools

---

## Planned Enhancements

- Scenario execution and visualization tools
- Pluggable backend integration for ecosystems (e.g., CouchDB, Ethereum, IPFS)
- Expanded IAM management capabilities via config-driven and GUI-based tools
- Dynamic ecosystem/service discovery in the dashboard

## How to Contribute

We welcome contributions from the community, including issue reports, feature suggestions, and documentation feedback.

- To propose changes or report issues, please use one of our [GitHub issue templates](https://github.com/usnistgov/ir8536-reference-implementation/issues/new/choose).
- See [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution guidance and project collaboration norms.

---

