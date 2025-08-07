# Code Directory for Meta-Framework Reference Implementation

This directory contains reference code that you can use to see how
multiple ecosystems can communicate with each other.

## Structure of the `code` directory

- `ecosystem-x.yml` — Example config file for running an ecosystem backend.
- `pythoncode` — The code on which the ecosystem backends
  and dashboard are based.

## Developer Setup

Inside the `pythoncode` folder you will find what most IDEs would consider
the root of a project, with typical Python files like `Pipfile`, `pyproject.toml`,
and `setup.cfg`. There is also a `Dockerfile`, which can be used if you
want to deploy the software in a container.

The `nisttrace` folder is the top level Python package, that is, a class
such as `TextRouter` is fully qualified as
`nisttrace.backend.router_text_based.TextRouter`

### Python Setup

Here are instructions to set up a Python environment at the command line.
To set up in an IDE, adapt these instructions according to your IDE procedures.

```shell
$ cd code
$ python3 -m venv venv
$ ./venv/bin/pip install -r pythoncode/requirements.txt
$ ./venv/bin/pip install -e pythoncode
$ ./venv/bin/nist-eco -c examples/ecoconfig-a.yml &
$ ./venv/bin/nist-eco -c examples/ecoconfig-b.yml &
$ ./venv/bin/nist-eco -c examples/ecoconfig-c.yml &
```

### Running the Backend Code

There are several things to get up and running. 
To run all three ecosystems in the example, use a series
of commands such as the following:

```shell
$ cd code
$ ./venv/bin/nist-eco -c examples/ecoconfig-a.yml &
$ ./venv/bin/nist-eco -c examples/ecoconfig-b.yml &
$ ./venv/bin/nist-eco -c examples/ecoconfig-c.yml &
```

### Running the Frontend Web Page

To run the sample web front end, that requires launching the `streamlit`
web server and pointing to the home page:

```shell
$ cd code
$ ./venv/bin/python3 -m streamlit run pythoncode/nisttrace/frontend/Home.py 
```

### Using Docker

We recommend you explore the `examples` folder to see an example of
launching several ecosystems and the web front end with Docker or Podman.

