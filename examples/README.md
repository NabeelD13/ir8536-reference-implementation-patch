# Read Me for `examples/`

Theis `examples`directory contains three configuration
files representing the same ecosystems discussed in the
NIST Traceability document.

### Running the Three Example Backend Ecosystems

To run all three ecosystems in the example, you will actually
be running the main codebase that resides in the
[`code/`](../code) directory.  Refer to the
[`code/README.md`](../code/README.md) file 
for installation instructions.

Use a series of commands such as the following:

```shell
$ cd examples
$ ../code/venv/bin/nisteco -c examples/ecoconfig-a.yml &
$ ../code/venv/bin/nisteco -c examples/ecoconfig-b.yml &
$ ../code/venv/bin/nisteco -c examples/ecoconfig-c.yml &
```

Or on Windows with command prompt:

```shell
c:\…> cd examples
c:\…> start ..\code\venv\Scripts\nisteco -c examples\ecoconfig-a.yml 
c:\…> start ..\code\venv\Scripts\nisteco -c examples\ecoconfig-b.yml 
c:\…> start ..\code\venv\Scripts\nisteco -c examples\ecoconfig-c.yml 
```

### Running the Frontend Web Page

The sample web front end gives a demonstration of populating
all three ecosystems with products. This is based on the
storyline discussed in the NIST Traceability document.

To run the sample web front end, launch the `streamlit`
web server and point to the home page:

```shell
$ cd examples
$ python3 -m venv venv
$ ./venv/bin/pip install -r requirements.txt
$ ./venv/bin/streamlit run website/Home.py 
```

And on Windows:

```shell
c:\…>  cd examples
c:\…>  python -m venv venv
c:\…>  .\venv\Scripts\pip install -r requirements.txt
c:\…>  .\venv\Scripts\streamlit run website\Home.py 
```


#### Loading Known Ecosystems

When you first launch the web page, you will need to tell it
where your ecosystems are, in other words, what are the endpoints
where it can find those ecosystems.  Probably you have three
ecosystems running locally on a sequence of ports.  If you followed
the example above, type `8301` in the first text field and hit `Enter`
or click outside the box. The web page will try to add the ecosystem
that you have running at `http://localhost:8301`.  Do the same for
`8302` and `8303`. It should look like this:

!["Homepage with three ecosystems loaded"](readme-images/homepage.avif "Home Page")

#### Populating Sample Data

If you click on the `Populate Samples` link on the left side
of the web page, you will have the option to fill the three
ecosystems with the example given in the original NIST Traceability
document:

!["Populate sample data beginning to work"](readme-images/populate1.avif "Populate Sample Data")

!["Populate sample data graph view"](readme-images/populate2.avif "Populate Sample Data Graph")

#### Creating a Make Record Manually

If you click on the `Make Record` link on the left side
of the web page, you can manually create a Make record in whichever
ecosystem you select.

Below we are creating an ACME Super-Genius chip:

!["Selected ecosystem where you will create a Make record"](readme-images/make1.avif "Selected Ecosystem")

!["Beginning to fill our ACME super genious record"](readme-images/make2.avif "Beginning to Fill Out Record")

!["The chip datablock type has suggested fields"](readme-images/make3.avif "Datablock Type for Chip")

!["The resulting JSON record in the ecosystem"](readme-images/make4.avif "Resulting JSON Record")

```json
{
  "recordId": "b9ad3e7d-f1cc-4c32-9bb4-25adca0e91e6",
  "eventOccurrenceTimestamp": "2025-08-13T18:37:58.862734Z",
  "eventRecordedTimestamp": "2025-08-13T18:37:58.862738Z",
  "organizationId": "ACME",
  "organizationUnitId": "Fab Dept",
  "eventType": "make",
  "productId": "Genius-2000",
  "makeTypeId": "chip",
  "makeDataBlock": {
    "arch": "coyote",
    "speed": 0.999,
    "units": "roadrunnermax"
  },
  "makeSupplementalLinks": []
}
```


### Command Line Populating the Ecosystems

The file [`populate_records.py`](populate_records.py)
is a command line version of pouplating the same records as
demonstrated in the web front end. It uses a minimal amount
of surrounding software (web libraries, etc) to more clearly
demonstrate how to access the ecosystems with simple RESTful
calls and manually-created JSON records.

If you already created a Python environment above, you can reuse
the `venv` Python environment.  

```shell
$ cd examples
$ ./venv/bin/python3 populate_records.py
```

The only external dependency
in this [`populate_records.py`](populate_records.py) file
is the common `requests` package, so if you already have
that in your system-wide Python installation, you might
be able to just do this:

```shell
$ cd examples
$ python3 populate_records.py
```

If you have the three backends running on `localhost` ports
8301, 8302, and 8303, you can just hit `Return` through the
prompts in the `populate_records.py` script.

```console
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

