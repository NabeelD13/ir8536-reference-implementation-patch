FROM python:3.12

WORKDIR /app
RUN python3 -m venv venv
RUN ./venv/bin/python3 -m pip install --upgrade pip
RUN ./venv/bin/python3 -m pip install pipenv

COPY Pipfile  ./

# 'lock' and 'sync' separately seems more reliable than 'update'
RUN ./venv/bin/python3 -m pipenv lock && ./venv/bin/python3 -m pipenv sync

COPY nisttrace nisttrace/
COPY pyproject.toml setup.cfg ./
RUN ./venv/bin/python3 -m pip install .

#ENTRYPOINT [ "./venv/bin/python3", "-m" ]
#
## This can be overridden in the compose file:
#CMD [  "nisttrace.backend.app", "-h"  ]
