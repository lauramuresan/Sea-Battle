FROM python:3.12-slim
WORKDIR /app
COPY client.py /app/client.py
RUN pip install --no-cache-dir tk
CMD ["python", "/app/client.py"]
