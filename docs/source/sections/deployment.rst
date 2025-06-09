Onboarding a Ecosystem Node
==========================

👤 Audience
-----------

- IT Administrators / Integrators
- Ecosystem Onboarding Engineers

🎯 Objective
------------

To add a new Ecosystem node to an existing Reference Implementation (RI) deployment
with proper configuration, trust registration, and dashboard visibility.

🛠 Prerequisites
----------------

- Access to the RI GitHub repository
- Docker and Docker Compose installed
- Access to shared ``ri_config.yaml``
- Ecosystem-specific config values (name, region, endpoints)

🧪 Steps
--------

**Step 1: Clone the RI Repository**

.. code-block:: bash

   git clone https://github.com/usnistgov/nccoe-supply-chain-traceability-ri.git
   cd nccoe-supply-chain-traceability-ri

**Step 2: Create a New Ecosystem from Template**

.. code-block:: bash

   cp -r ecosystem-x/ ecosystem-supplier/
   cd ecosystem-supplier/

Modify ``.env`` or config values:

- ``NODE_NAME=supplier-node``
- ``API_PORT=5052``
- ``UI_PORT=8052``

**Step 3: Register Ecosystem in ``ri_config.yaml``**

Edit ``/config/ri_config.yaml`` and add:

.. code-block:: yaml

   ecosystems:
     supplier-node:
       host: localhost
       api_port: 5052
       ui_port: 8052
       roles: ["supplier"]
       trust_anchor: true
       visible_in_dashboard: true

**Step 4: Start the Node**

.. code-block:: bash

   docker-compose up -d

Verify:

- API: ``http://localhost:5052/api/health``
- UI: ``http://localhost:8052/``

**Step 5: Confirm Node in Dashboard**

Open the dashboard (usually at ``http://localhost:8501/``) and confirm that
``supplier-node`` appears under discovered nodes.

✅ Outcome
----------

Your Ecosystem node is now registered and running, with traceability endpoints available
and integrated into the main dashboard.

📦 Optional: Seed Sample Events
-------------------------------

Use the simulation script:

.. code-block:: bash

   python tools/simulate_event.py --node supplier-node --type "shipment" --target distributor-node

📚 Related References
---------------------

- ``ecosystem-x/README.md`` – Node structure
- ``dashboard/docs/architecture.md`` – Node discovery logic
