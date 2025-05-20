# Documentation for the Meta-Framework Reference Implementation

This folder contains the Sphinx-based documentation for the Reference Implementation (RI) of the Meta-Framework described in [NIST IR 8536](https://csrc.nist.gov/publications/detail/nistir/8536/draft).

The documentation includes:
- Project overview and goals
- System architecture
- Identity and access control design
- Traceability flow examples
- Deployment and development guidance

---

## 🛠️ Building the Documentation

The Sphinx docs can be built using the provided `make.bat` script (on Windows) or `Makefile` (on Unix-like systems).

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> You may need to generate `requirements.txt` from your `pyproject.toml` if using Poetry.

### 3. Navigate to the documentation source folder

```bash
cd docs/source
```

### 4. Build the HTML documentation

```bash
make html
```

### 5. View the documentation

Open the following file in your browser:

```
docs/source/_build/html/index.html
```

---

## 🔄 Clean and Rebuild

To remove old builds and start fresh:

```bash
make clean
make html
```

---

## 📝 Notes

- You can also generate alternate formats (PDF, JSON, EPUB, etc.) using other make targets.
- All `.rst` topic files are stored in `docs/source/sections/`.
- Images should be stored in `docs/source/images/` or `_static/`.

---

## 📬 Contact

Maintained by Michael Pease  
NIST EL, Systems Integration Division  
michael.pease@nist.gov