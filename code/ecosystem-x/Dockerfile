FROM python:3.10-slim

WORKDIR /app

COPY webui /app/webui
COPY api /app/api
COPY db /app/db

RUN pip install flask

EXPOSE 5000

CMD ["python", "webui/app.py"]