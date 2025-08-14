# Read Me for `code/`

This is the software project folder for the ecosystem backends.
It is a Python project with typical associated files.

## Developer Setup

Inside this folder you will find what most IDEs would consider
the root of a project, with typical Python files
like `requirements.txt`, `pyproject.toml`,
and `setup.cfg`.

The `ecosystem` folder is the top level Python package, that is, a class
such as `TextRouter` is fully qualified as
`ecosystem.router_text_based.TextRouter`

### Python Setup

Here are instructions to set up a Python environment at the command line.
To set up in an IDE, adapt these instructions according to your IDE procedures.

```shell
$ cd code
$ python3 -m venv venv
$ ./venv/bin/pip install -r requirements.txt
$ ./venv/bin/pip install -e .
$ ./venv/bin/nisteco
```

Some options to try:

```shell
$ ./venv/bin/nisteco -h
$ ./venv/bin/nisteco -c ecoconfig-example.yml
```

Or on Windows with the command prompt you might have some variations:

```shell
c:\…> cd code
c:\…> python -m venv venv
c:\…> .\venv\Scripts\pip install -r requirements.txt
c:\…> .\venv\Scripts\pip install -e .
c:\…> .\venv\Scripts\nisteco 
```


# NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.