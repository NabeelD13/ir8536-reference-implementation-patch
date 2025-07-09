FROM python:3.12

WORKDIR /app
RUN python3 -m venv venv
RUN ./venv/bin/python3 -m pip install --upgrade pip
RUN ./venv/bin/python3 -m pip install pipenv

#COPY lib lib
RUN #./venv/bin/python3 -m pip install lib/*.whl

COPY Pipfile  ./
RUN ./venv/bin/python3 -m pipenv lock
RUN ./venv/bin/python3 -m pipenv sync

#COPY giw giw/
#COPY Sent_to_Harder_6_May_2025 Sent_to_Harder_6_May_2025/
COPY nisttrace nisttrace/
COPY pyproject.toml setup.cfg ./
RUN ./venv/bin/python3 -m pip install .

ENTRYPOINT [ "./venv/bin/python3", "-m" ]
#ENTRYPOINT [ "./venv/bin/python3", "-m", "nisttrace.backend.app", "-h" ]
CMD [  "nisttrace.backend.app", "-h"  ]
