import json 
import psycopg2
from kafka import KafkaConsumer

KAFKA_TOPIC='bank_customers' 
KAFKA_BROKER=['kafka:9092']

conn = psycopg2.connect(
    dbname="bank_dw",
    user="admin",
    password="admin",
    host="postgres",
    port="5432"
)
cursor = conn.cursor()
print("Connexion à Kafka...")
consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=KAFKA_BROKER,
    value_deserializer=lambda x: json.loads(x.decode('utf-8')),
    api_version=(2, 5, 0),
    group_id='1ERE_GROUPE',
)
print(" Connected to Kafka, waiting for messages...")
for message in consumer: 
    data = message.value
    print(f"Ligne reçue: {data}")

    cursor.execute("""
        INSERT INTO customer_churn (
            customer_id, credit_score, country, gender, age, tenure, balance, products_number, credit_card, active_member, estimated_salary, churn
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (customer_id) DO NOTHING
    """, (
        data.get('customer_id'), data.get('credit_score'), data.get('country'), data.get('gender'),
        data.get('age'), data.get('tenure'), data.get('balance'), data.get('products_number'),
        data.get('credit_card'), data.get('active_member'), data.get('estimated_salary'), data.get('churn')
    ))
    conn.commit()
