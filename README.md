# Meta-Framework Reference Implementation

## Purpose Overview

This repository provides the reference implementation (RI) / minimum viable product (MVP) for investigating and exploring the concepts and ideas presented in the [NIST IR 8536: Supply Chain Principles: A Manufacturing Meta-Framework](https://www.nccoe.nist.gov/projects/supply-chain-traceability-principles-manufacturing-meta-framework) publication. NIST and MITRE jointly developed the RI/MVP to demonstrate and investigate supply chain traceability across multiple independently governed ecosystems.

> **Maturity Level:** Early-stage research artifact  
> This code is for research, prototyping, and experimentation only.  It is not production-grade software.

## Project Goals

The goals of this RI are to:

- Demonstrate multi-ecosystem traceability.
- Validate the data model, traceability link, and data integrity from NIST IR 8536.
- Support experimentation with cybersecurity, interoperability, and governance.

The implementation focuses on laboratory experimentation, with modular, configuration-driven components that allow ecosystems and workflows to be customized.

## Disclaimers / Disclosures

### Product Disclaimer
Certain equipment, instruments, software, or materials are identified in this paper in order to specify the experimental procedure adequately.  Such identification is not intended to imply recommendation or endorsement of any product or service by NIST, nor is it intended to imply that the materials or equipment identified are necessarily the best available for the purpose.

### Funding
This effort is funded by the U.S. National Institute of Standards and Technology (NIST).

### Use of Generative AI
The test provided in README and other files within the repository was edited with the assistance of NIST Enterprise subscription to Grammarly, which includes Generative AI tools, developed by Grammarly Inc. Grammarly was used to refine language, improve clarity, and enhance readability in accordance with the authors’ instructions. All content, scientific claims, and conclusions have been reviewed and verified by the authors to ensure accuracy and originality.

---

## Architecture (High-Level)
The RI currently implements the minimum viable product (MVP) described in NIST IR 8536 Figure 4 below. The RI offers three example ecosystems: a Microelectronics manufacturer (ME-001), an Operational Technology Integrator (OT-001), and an Acquirer (CI-001).

![Figure 4 from NIST IR 8536: A complex supply chain diagram with horizontal depiction of value chain events, supply chain traceability events, and representation of traceability events as recorded in Ecosystems with Trusted Data Repositories specific to industries.  Vertically, Manufacturers and an Acquirer are shown as being members of Ecosystems.  Members have accessibility to traceability records through trace back actions.](images/IR8536Figure4.png)
 
These ecosystems are established within the RI minimum viable product (MVP) with:

-	**Manufacturer Roles and Ecosystem Implementations:** Microelectronics Manufacturer role (Ecosystem-A), OT Integrator role (Ecosystem-B), and Critical Infrastructure Acquirer role (Ecosystem-C)
-	**Traceability Records:** Record key supply chain events in traceability records such as Make → Ship → Receive → Assemble → Employ
-	**Trusted Data Repository:** NIST IR 8536 is technology neutral. This RI currently defaults to text files for the trusted data repository and includes NoSQL as an option. 
-	**Dashboard:** Lightweight Python web server for viewing ecosystem records and traceability links.

The following figure graphically shows the RI/MVP example components provided.

![Figure showing three independent ecosystems supporting the ME-001, OT-001, and CI-001 entites and the components such as API and data repositories stored/provided by each ecosystem along with a separate dashboard/admin interface for monitoring the environment](images/mvp_architecture.png)

---

## Repository Structure (Technical)

```
/code
  Core Python implementation for creating and managing ecosystems.
  ↳ /ecosystem – project files supporting ecosystem definition and traceability APIs.
  ↳ [See code/README.md and code/ecosystem/README.md]

/examples
  Configurations and scripts for the three example ecosystems from IR 8536.
  ↳ /dashboard – lightweight Python web server for viewing traceability records.
       ↳ /datablocktypes – definitions of record/block types for the dashboard.
       ↳ /pages – UI views for browsing ecosystem records.
  ↳ /datablocktypes – shared traceability block type definitions.
  ↳ [See examples/README.md, examples/dashboard/README.md, etc.]

populate_records.py
  Demonstration script to insert Make, Ship, Receive, Assemble, and Employ records
  into ecosystems and link them using traceability metadata.
```
---

## Cross-Reference: Records and Code Mapping

The *populate_records.py* script demonstrates how to generate and submit supply chain events defined in NIST IR 8536 §4 (Interaction Diagrams). Each event corresponds to an ecosystem role and interaction type from the IR.

| IR 8536 Interaction |	Ecosystem Role	| Example Event | Code Artifact |
| ------------------- | --------------- | ------------- | ------------- |
| §4.1.1 – Make Record<br/>§4.1.2 – Ship Record | Microelectronics Manufacturer (ME-001) |	make<br/>ship	| populate_records.py #Step 2<br/>function: step2_make_chip |
| §4.1.3 – Receive Record<br/>§4.1.4 – Assemble Record | OT Integrator (OT-001) | receive<br/>assemble | populate_records.py #Step 3<br/>function: step3_make_control_panel |
| §4.1.5 – Employ Record | Critical Infrastructure Acquirer (CI-001) | employ | populate_records.py #Step 4<br/>function: step4_employ_control_panel |

> Running populate_records.py will stitch together traceability links across ecosystems, producing a chain consistent with Figures 10–14 in NIST IR 8536.

---

## Installation and Technical Requirements

### Requirements

This software is purely Python-based, so it will run on many
platforms. It has been tested on Windows, Mac, and Linux (RHEL and Ubuntu).
It was developed with Python v3.9, and should be easily
compatible with other versions.

### Setup Instructions

For detailed setup instructions, see the
[README.md](code/README.md) file in the `code/` directory.

!["Homepage with three ecosystems loaded"](examples/dashboard/readme-images/view1.avif "Home Page")

---

## Documentation

For a deep dive into the technical architecture, data schemas, and governance considerations of this reference implementation, please see our [Technical Documentation.](./docs/README.md)

## Contact Information

**Project Lead**: Michael Pease  
**Organization**: National Institute of Standards and Technology (NIST)  
**Division**: Information Technology Laboratory – Applied Cybersecurity Division
**Group**: Cybersecurity and Privacy Applications Group  
**Email**: michael.pease@nist.gov

**Researcher**: Evan Wallace
**Organization**: National Institute of Standards and Technology (NIST)  
**Division**: Engineering Laboratory – Systems Integration Division
**Group**: Process Engineering Group  
**Email**: evan.wallace@nist.gov

**Developer**: Dr. Robert W Harder  
**Organization**: MITRE  
**Email**: rharder@mitre.org

**Documentation and Design**: Harvey G Reed  
**Organization**: MITRE  
**Email**: hreed@mitre.org

---

## Related Materials

- [NCCoE Project Overview and Link to Latest NIST IR 8536](https://www.nccoe.nist.gov/projects/supply-chain-traceability-principles-manufacturing-meta-framework)

---

## Citation Guidance

When referencing this repository or the Meta-Framework, please cite:

```
Pease M., Harder R., Reed H. (2024). Reference Implementation for Meta-Framework: Supply Chain Traceability (NIST IR 8536). 
https://github.com/usnistgov/ir8536-reference-implementation
```

A DOI will be provided once assigned.

---

## Licensing

This project is released under the NIST Public Domain License. See [LICENSE](LICENSE.md) for details.

If this repository includes third-party dependencies, their licensing terms will be documented
in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).

---

## Repository Metadata

- Maintainers and code reviewers are listed in [`CODEOWNERS`](CODEOWNERS).
- Project metadata is available in [`CODEMETA.yaml`](CODEMETA.yaml), classifying this work under:
    - **Themes**: Manufacturing > Supply Chain
    - **Categories**: Simulation, Tools

---

## Planned Enhancements

Please see the [`project backlog`](./BACKLOG.md) for a list of suggested enhancements and their current status.

## How to Contribute

We welcome contributions from the community, including issue reports, feature suggestions, and documentation feedback.

- To propose changes or report issues, please use one of
  our [GitHub issue templates](https://github.com/usnistgov/ir8536-reference-implementation/issues/new/choose).
- See [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution guidance and project collaboration norms.

---

