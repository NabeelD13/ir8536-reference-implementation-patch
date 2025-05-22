FROM python:3.10-slim
WORKDIR /app
COPY webui /app/webui
COPY config /app/config
RUN pip install flask pyyaml
EXPOSE 5000
CMD ["python", "webui/app.py"]