# README for `examples/dashboard/`

## Ecosystem Dashboard Web Page in Python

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
$ ./venv/bin/streamlit run app.py 
```

And on Windows:

```shell
c:\…>  cd examples/dashboard
c:\…>  python -m venv venv
c:\…>  .\venv\Scripts\pip install -r requirements.txt
c:\…>  .\venv\Scripts\streamlit run app.py 
```

#### Loading the  Web Page

When you first launch the web page, you will need to tell it
where your ecosystems are, in other words, what are the endpoints
where it can find those ecosystems. Probably you have three
ecosystems running locally on a sequence of ports. If you followed
the example above, type `8301` in the first text field and hit `Enter`
or click outside the box. The web page will try to add the ecosystem
that you have running at `http://localhost:8301`. Do the same for
`8302` and `8303`. It should look like this:

!["Homepage with three ecosystems loaded"](readme-images/view1.avif "Home Page")

#### View Records in an Ecosystem

If you click the selection box in the left column of the table,
you will see the records that are already in that ecosystem.
You can view the raw JSON record as well as the traceability link:

!["Selecting a record within an ecosystem"](readme-images/view2.avif "Select Record")

If you scroll further down you will see a directed graph showing
a traceability chain ending in the record you selected:

!["Traceability chain leading to a record"](readme-images/view3.avif "Traceability Chain")

#### Populate Records in All Three Ecosystems

If you click on the `Populate Records` link on the left side
of the web page, you will have the option to fill the three
ecosystems with the example given in the original NIST Traceability
document:

!["Populate records page"](readme-images/populate1.avif "Populate Records")

!["Begin populating records"](readme-images/populate2.avif "Begin Populating Records")

You can view the JSON record for any of the records that are created:

!["View JSON records"](readme-images/populate3.avif "View JSON Records")

And at the end you will see a directed graph illustrating the
complete traceability chain of the sample records.

!["Traceability chain of sample records"](readme-images/populate4.avif "Traceability Chain")


# NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.