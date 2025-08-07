FROM python:3.12

WORKDIR /app
RUN python3 -m venv venv
RUN ./venv/bin/pip install --upgrade pip

COPY requirements.txt ./
RUN ./venv/bin/pip install -r requirements.txt

COPY nisttrace nisttrace/
COPY pyproject.toml setup.cfg ./
RUN ./venv/bin/pip install -e .


