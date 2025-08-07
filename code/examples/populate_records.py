# -*- coding: utf-8 -*-
"""
Here is standalone example of posting records to three ecosystems,
collecting their traceability links, linking them together, and
investigating those links.

This example uses none of the codebase provided in this repository.
It is 100% restful HTTP calls with manually-created JSON records.
It would be a good example to follow if you wanted to try this in
another programming language.

The output of the script should look something like this:

```
Example, populating three ecosystems with linked records
Please enter three base URLs to the APIs of three ecosystems.
You can also enter just a port number, if you mean that the ecosystem API resides on localhost.

Enter the first ecosystem base URL or port number (default 8301): <hit return>
	Assuming http://localhost:8301
Enter the first ecosystem base URL or port number (default 8302): <hit return>
	Assuming http://localhost:8302
Enter the first ecosystem base URL or port number (default 8303): <hit return>
	Assuming http://localhost:8303
Verifying three ecosystems:
Verifying ecosystem at http://localhost:8301 ... Success. Micro Electronics is online.
Verifying ecosystem at http://localhost:8302 ... Success. Operational Technology is online.
Verifying ecosystem at http://localhost:8303 ... Success. Critical Infrastructure is online.

Microelectronics MEP-001 makes and ships a microchip…
	Successfully posted chip: http://localhost:8301/records/fetch/220E73E40660B639167BB6515475D84F25C51805DFE8F5D9C8D6A3F661906CF9
	Successfully posted shipment: http://localhost:8301/records/fetch/95899199D98AF40BACCB003FCBCB013021BFBECAEFF5934E922F6638701F85FD

Operational Technology OT-001 makes and ships a control panel…
	Successfully fetched shipment link from http://localhost:8301/records/fetch/95899199D98AF40BACCB003FCBCB013021BFBECAEFF5934E922F6638701F85FD
	Successfully posted receive record: http://localhost:8302/records/fetch/DEC595B8BBFDCA453D40A944EBF4C8131FB64158343760F0331C64EC3CDC8658
	Successfully posted firmware record: http://localhost:8302/records/fetch/E9371E65B43299D67CAD0047BFBB1DED2196CC5B5B2A8F2AEEAA5F40DEC50F2C
	Successfully posted control panel assembly record: http://localhost:8302/records/fetch/A3A5BF65CC615CA6C953A30DBA96B221839031F4591BC84826675E5E80041B19
	Successfully posted control panel shipment: http://localhost:8302/records/fetch/CEC82E20FF87EE1DC31C5F55C3521A1425C5674DD9EBC1BC8C7B6543DB90BA56

Critical Infrastructure CI-001 receives and employs control panel…
	Successfully fetched shipment link from http://localhost:8302/records/fetch/CEC82E20FF87EE1DC31C5F55C3521A1425C5674DD9EBC1BC8C7B6543DB90BA56
	Successfully posted receive record: http://localhost:8303/records/fetch/739D84C90DC85C2B930A61A5154E8FA323BAE00811D4E61892A912CF4B2D9C28
	Successfully posted employ record: http://localhost:8303/records/fetch/87F0AA8B37DBF5AAD5D810EE8B3FD5F0F868F7D897F7EC7153A48D32C34F0EBD

Success! Now, starting at the end, with the employ record, we'll trace back to the beginning
Employ link: http://localhost:8303/records/fetch/87F0AA8B37DBF5AAD5D810EE8B3FD5F0F868F7D897F7EC7153A48D32C34F0EBD
'employ': Critical Infrastructure CI-001 employed DoorControl-a006f42f: {'door': '203A', 'installDate': '2025-04-01'}
	'receive': Critical Infrastructure CI-001 received shipment from: Operational Technology OT-001
		'ship': Operational Technology OT-001 shipped item to: Critical Infrastructure CI-001
			'assemble': Operational Technology OT-001 assembled control-panel-70b1f016 from 2 components:
				'receive': Operational Technology OT-001 received shipment from: Microelectronics MEP-001
					'ship': Microelectronics MEP-001 shipped item to: Operational Technology OT-001
						'make': Microelectronics MEP-001 made 'chip-2000-0a888001'
				'make': Operational Technology OT-001 made 'firmware-f8cd6cd2'
```

NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.
"""
import json
import logging
import sys
import uuid
from typing import Tuple
from urllib.parse import urljoin

import requests

__author__ = "Robert Harder, PhD"
__email__ = "rharder@mitre.org"

logger = logging.getLogger(__name__)


def main():
    print("Example, populating three ecosystems with linked records")

    # Step 1: Collect ecosystem information from the user
    eco1_url, eco2_url, eco3_url = step1_get_ecosystems_from_user()

    # Step 2: Micro Electr makes a chip and ships it to OpTech
    chip_shipped_link = step2_make_chip(eco1_url)

    # Step 3: With the shipment link, OpTech turns the chip into a product and ships to Critical Infrastucture
    control_panel_shipped_link = step3_make_control_panel(eco2_url, chip_shipped_link)

    # Step 4: With shipment link, Critical Infrastructure receives and employs control panel
    employ_link = step4_employ_control_panel(eco3_url, control_panel_shipped_link)

    # Step 5: Now trace backwards from employ all the way back
    step5_trace_records_back(employ_link)


def step1_get_ecosystems_from_user() -> Tuple[str, str, str]:
    """Collects three ecosystem URLs from the user.  Does not return without having confirmed
    three good ecosystems and verifying that the /info endpoint returns data."""
    print("""Please enter three base URLs to the APIs of three ecosystems.  
You can also enter just a port number, if you mean that the ecosystem API resides on localhost.
""")
    eco_urls: list[str] = []
    suggested_port = 8301
    while len(eco_urls) < 3:
        resp = input(f"Enter the first ecosystem base URL or port number (default {suggested_port}): ")
        if not resp.strip():
            resp = str(suggested_port)
        try:
            resp = int(resp)
            suggested_port = resp + 1
            url = f"http://localhost:{resp}"
            eco_urls.append(url)
            print(f"  Assuming {url}")

        except ValueError:
            eco_urls.append(resp)

    print("Verifying three ecosystems:")
    any_failed = False
    for eco_url in eco_urls:
        print(f"Verifying ecosystem at {eco_url} ... ", end="", flush=True)
        try:
            resp = requests.get(urljoin(eco_url, "/info"))
        except Exception as ex:
            print(f"FAILED! {ex}")
            any_failed = True
            continue

        if resp.status_code == 200:
            print(f"Success. {resp.json().get('title')} is online.")
        else:
            print(f"Failed! {resp.status_code} {resp.text}")
            any_failed = True

    if any_failed:
        print("Cannot continue without three good ecosystem base URLs.")
        sys.exit(1)

    return eco_urls[0], eco_urls[1], eco_urls[2]


def step2_make_chip(eco1_url: str) -> dict:
    """Create a chip in the Microsystems Ecosystem and ship it to the operational technology company."""

    micro_company_name = "Microelectronics MEP-001"
    optech_company_name = "Operational Technology OT-001"

    # Step 1: Make a chip
    print(f"\n{micro_company_name} makes and ships a microchip…")
    chip_make_record = {
        "eventType": "make",
        "productId": f"chip-2000-{str(uuid.uuid4())[:8]}",
        "organizationId": micro_company_name,
        "makeTypeId": "chip",
        "makeDataBlock": {
            "arch": "arm64",
            "speed": 1.2,
            "units": "Ghz"
        }
    }
    resp = requests.post(urljoin(eco1_url, "/records/create"), json=chip_make_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: "
              f"{resp.status_code} {json.dumps(resp.json(), indent=2)}", file=sys.stderr)
        sys.exit(resp.status_code)
    chip_link = resp.json()
    print(f"  Successfully posted chip: {chip_link['resourceLink']}")

    # Step 2: Ship it to OpTech
    ship_record = {
        "eventType": "ship",
        "shipId": f"Ship {chip_make_record['productId']} to {optech_company_name}",
        "organizationId": micro_company_name,
        "shipComponentEventLink": chip_link,
        "shipTypeId": "shipment",
        "shipDataBlock": {
            "agent": "UPS",
            "tracking": str(uuid.uuid4())[:12],
            "destination": {
                "recipient": optech_company_name,
                "recipient2": "John Doe",
                "street": "123 Main St",
                "city": "Normalville",
                "state": "CO",
                "zip": "80918",
                "country": "USA"
            },
            "sender": {
                "recipient": micro_company_name,
                "street": "9876 County Rd 12",
                "city": "Cody",
                "state": "WY",
                "zip": "82414",
                "country": "USA"
            }
        },
    }
    resp = requests.post(urljoin(eco1_url, "/records/create"), json=ship_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    shipment_link = resp.json()
    print(f"  Successfully posted shipment: {shipment_link['resourceLink']}")
    return shipment_link


def step3_make_control_panel(eco2_url: str, chip_shipped_link: dict) -> dict:
    """Using the chip received from Micro Electr, make a control panel and ship to critical infrastructure."""

    optech_company_name = "Operational Technology OT-001"
    crit_company_name = "Critical Infrastructure CI-001"
    print(f"\n{optech_company_name} makes and ships a control panel…")

    # Step 1: Retrieve chip from shipment
    resp = requests.get(chip_shipped_link['resourceLink'])
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"Error fetching traceability link: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    chip_shipped_record = resp.json()
    print(f"  Successfully fetched shipment link from {chip_shipped_link['resourceLink']}")

    # Step 2: Make our own Receive record inside our ecosystem
    receive_record = {
        "eventType": "receive",
        "receiveId": f"Received shipment: {chip_shipped_record.get('productId')}",
        "organizationId": optech_company_name,
        "receiveEventLink": chip_shipped_link,
        "receiveTypeId": "shipment",
        "receiveDataBlock": chip_shipped_record['shipDataBlock'],
    }
    resp = requests.post(urljoin(eco2_url, "/records/create"), json=receive_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    receive_link = resp.json()
    print(f"  Successfully posted receive record: {receive_link['resourceLink']}")

    # Step 3: Make firmware to go with the chip
    firmware_make_record = {
        "productId": f"firmware-{str(uuid.uuid4())[:8]}",
        "organizationId": optech_company_name,
        "organizationUnitId": "Firmware Division"
    }
    resp = requests.post(urljoin(eco2_url, "/records/create"), json=firmware_make_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    firmware_link = resp.json()
    print(f"  Successfully posted firmware record: {firmware_link['resourceLink']}")

    # Step 4: Assemble chip and firmware into one
    control_panel_asy_record = {
        "assembleId": f"control-panel-{str(uuid.uuid4())[:8]}",
        "organizationId": optech_company_name,
        "assembleComponentEventLinks": [receive_link, firmware_link]
    }
    resp = requests.post(urljoin(eco2_url, "/records/create"), json=control_panel_asy_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    control_panel_asy_link = resp.json()
    print(f"  Successfully posted control panel assembly record: {control_panel_asy_link['resourceLink']}")

    # Step 5: Ship control panel to critical infrastructure
    ship_control_panel_record = {
        "shipId": f"Ship control panel {control_panel_asy_record['assembleId']} to {crit_company_name}",
        "organizationId": optech_company_name,
        "shipComponentEventLink": control_panel_asy_link,
        "shipTypeId": "shipment",
        "shipDataBlock": {
            "agent": "UPS",
            "tracking": str(uuid.uuid4())[:12],
            "sender": {
                "recipient": optech_company_name,
                "street": "123 Main St",
                "city": "Normalville",
                "state": "CO",
                "zip": "80918",
                "country": "USA"
            },
            "destination": {
                "recipient": crit_company_name,
                "recipient2": "Michael Smith",
                "street": "123 Industrial Lane",
                "city": "Austin",
                "state": "TX",
                "zip": "73301",
                "country": "USA"
            }
        }
    }
    resp = requests.post(urljoin(eco2_url, "/records/create"), json=ship_control_panel_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    ship_control_panel_link = resp.json()
    print(f"  Successfully posted control panel shipment: {ship_control_panel_link['resourceLink']}")
    return ship_control_panel_link


def step4_employ_control_panel(eco_url: str, control_panel_shipped_link: dict) -> dict:
    """Using the control panel received from OpTech and employ it."""

    crit_company_name = "Critical Infrastructure CI-001"
    print(f"\n{crit_company_name} receives and employs control panel…")

    # Step 1: Retrieve control panel from shipment
    resp = requests.get(control_panel_shipped_link['resourceLink'])
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"Error fetching traceability link: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    control_panel_shipped_record = resp.json()
    print(f"  Successfully fetched shipment link from {control_panel_shipped_link['resourceLink']}")

    # Step 2: Make our own Receive record inside our ecosystem
    receive_record = {
        "eventType": "receive",
        "receiveId": f"Received shipment: {control_panel_shipped_record.get('productId')}",
        "organizationId": crit_company_name,
        "receiveEventLink": control_panel_shipped_link,
        "receiveTypeId": "shipment",
        "receiveDataBlock": control_panel_shipped_record['shipDataBlock'],
    }
    resp = requests.post(urljoin(eco_url, "/records/create"), json=receive_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    receive_link = resp.json()
    print(f"  Successfully posted receive record: {receive_link['resourceLink']}")

    # Step 3: Employ the control panel
    employ_control_panel_record = {
        "employId": f"DoorControl-{str(uuid.uuid4())[:8]}",
        "organizationId": crit_company_name,
        "organizationUnitId": "Security Dept",
        "employTypeId": None,
        "employDataBlock": {"door": "203A", "installDate": "2025-04-01"},
        "employComponentEventLinks": [receive_link, ],
        "employSupplementalLinks": None,
    }
    resp = requests.post(urljoin(eco_url, "/records/create"), json=employ_control_panel_record)
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"  Error posting record to ecosystem: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(resp.status_code)
    employ_link = resp.json()
    print(f"  Successfully posted employ record: {employ_link['resourceLink']}")
    return employ_link


def step5_trace_records_back(employ_link):
    print("\nSuccess! Now, starting at the end, with the employ record, we'll trace back to the beginning")
    print(f"Employ link: {employ_link['resourceLink']}")
    recurse_records(employ_link, level=0)


def recurse_records(link: dict, level: int):
    """Recursively inspect objects and write to console."""
    if not link:
        return
    level = level or 0

    resp = requests.get(link['resourceLink'])
    if 200 > resp.status_code or resp.status_code >= 300:
        print(f"{'  ' * level}Error retrieving record from {link['resourceLink']}: {resp.status_code} {resp.text}")
        sys.exit(resp.status_code)
    record = resp.json()

    # Print some info, different depending on record type
    if record['eventType'] == "make":
        print(f"{'  ' * level}'{record['eventType']}': "
              f"{record.get('organizationId')} made '{record.get('productId')}'")

    elif record['eventType'] == "receive":
        print(f"{'  ' * level}'{record['eventType']}': "
              f"{record.get('organizationId')} "
              f"received shipment from: {record.get('receiveDataBlock', {}).get('sender', {}).get('recipient')}")
        recurse_records(record.get('receiveEventLink'), level=level + 1)

    elif record['eventType'] == "ship":
        print(f"{'  ' * level}'{record['eventType']}': "
              f"{record.get('organizationId')} "
              f"shipped item "
              f"to: {record.get('shipDataBlock', {}).get('destination', {}).get('recipient')}")
        recurse_records(record.get('shipComponentEventLink'), level=level + 1)

    elif record['eventType'] == "employ":
        print(
            f"{'  ' * level}'{record['eventType']}': {record.get('organizationId')} "
            f"employed {record.get('employId')}: {record.get('employDataBlock')}")
        for sub_link in record.get("employComponentEventLinks", []):
            recurse_records(sub_link, level=level + 1)

    elif record['eventType'] == "assemble":
        asy_links = record.get('assembleComponentEventLinks', [])
        print(f"{'  ' * level}'{record['eventType']}': {record.get('organizationId')} "
              f"assembled {record.get('assembleId')} "
              f"from {len(asy_links)} components:")
        for sub_link in asy_links:
            recurse_records(sub_link, level=level + 1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    for hush in ("urllib3",):
        logging.getLogger(hush).setLevel(logging.WARNING)

    main()
