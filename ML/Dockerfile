FROM python:3.10-slim

WORKDIR /app/ML

COPY . .

RUN pip install --no-cache-dir pandas scikit-learn joblib psycopg2-binary

CMD ["python", "train_model.py"]