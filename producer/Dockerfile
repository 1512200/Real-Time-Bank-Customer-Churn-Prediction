FROM python:3.10-slim
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . /app
RUN chmod +x /app/wait-for-it.sh

RUN pip install --no-cache-dir pandas kafka-python psycopg2-binary
CMD ["sh", "-c", "./wait-for-it.sh kafka:9092 -- python kafka_producer.py"]
