# Code Directory for Meta-Framework Reference Implementation

This directory contains source code and deployment assets for the ecosystems and related components of the reference implementation of the Meta-Framework for Supply Chain Traceability (NIST IR 8536).

---

## Ecosystem Templates

### `ecosystem-x/` – Starter Template

This is a scaffold for creating a new ecosystem node that includes:

- `api/`: A simple Flask-based API for creating and retrieving traceability records.
- `webui/`: A lightweight web client interface built with HTML, JavaScript, and Flask for:
  - Writing and saving scripts (e.g., JSON payloads)
  - Executing scripts against the local ecosystem API
  - Editing and managing test scenarios from the browser
- `db/`: Persistent storage for ecosystem-specific data, such as:
  - SQLite databases
  - Stored JSON record files
  - Hash-linked metadata

---

## 🔄 How to Use the Ecosystem Template

The `ecosystem-x/` folder is intended to be **copied and customized** for each new ecosystem instance.

### 🧪 Step-by-Step: Creating a New Ecosystem Instance

1. **Copy the template**
   ```bash
   cp -r ecosystem-x ecosystem-a
   ```

2. **Rename and update**
   - Update service and container names in `docker-compose.yml`
   - Adjust exposed ports (e.g., `5000` to `5001`)
   - Edit environment variables if necessary

3. **Customize components**
   - `api/`: Add logic for data formats, validation, signatures, or product-specific models
   - `webui/`: Modify UI elements to reflect the ecosystem's roles, workflows, or data templates
   - `db/`: Adapt storage layer (e.g., switch from SQLite to JSON files or external DB)

4. **Build and run the new instance**
   ```bash
   cd ecosystem-a
   docker-compose up --build
   ```

5. **Access your new ecosystem**
   - Web UI: `http://localhost:5001`
   - API Root: `http://localhost:8001` (if API is separately exposed)

---

## Roadmap for Ecosystem Services

Future versions may include:
- Token-based authentication and IAM integration
- Plug-in support for different data backends (e.g., CouchDB, IPFS, Ethereum)
- Product type definitions for schema-based record builders
- Integration with centralized or decentralized governance layers

---

For more details, see the top-level project documentation in `/docs/`.