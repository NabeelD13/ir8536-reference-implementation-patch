# Ecosystem Dashboard Web Page in Python

This directory has a simple website that demonstrates some of the ways
to access and populate ecosystems. It can show basic stats on several
ecosystems (those using the endpoints in
the [`code/`](../code) directory).

### Running the Dashboard Web Page

The sample web dashboard gives a demonstration of populating
all three ecosystems with products. This is based on the
storyline discussed in the NIST Traceability document.

To run the sample web dashboard, launch the `streamlit`
web server and point to the home page:

```shell
$ cd examples/dashboard
$ python3 -m venv venv
$ ./venv/bin/pip install -r requirements.txt
$ ./venv/bin/streamlit run Home.py 
```

And on Windows:

```shell
c:\…>  cd examples/dashboard
c:\…>  python -m venv venv
c:\…>  .\venv\Scripts\pip install -r requirements.txt
c:\…>  .\venv\Scripts\streamlit run Home.py 
```

#### Loading Known Ecosystems on the Web Page

When you first launch the web page, you will need to tell it
where your ecosystems are, in other words, what are the endpoints
where it can find those ecosystems. Probably you have three
ecosystems running locally on a sequence of ports. If you followed
the example above, type `8301` in the first text field and hit `Enter`
or click outside the box. The web page will try to add the ecosystem
that you have running at `http://localhost:8301`. Do the same for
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

# NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.