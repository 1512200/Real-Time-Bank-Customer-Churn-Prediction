import pandas as pd 
from kafka import KafkaProducer
import time
import json
import os
time.sleep(10) 
KAFKA_TOPIC='bank_customers'
KAFKA_BROKER=['kafka:9092']
csv_file='/app/data/Bank_Customers.csv'


producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda x: json.dumps(x).encode('utf-8'),
    api_version=(2, 5, 0)
)

# Fichier pour sauvegarder les IDs déjà envoyés
sent_ids_file = 'sent_ids.txt'
if os.path.exists(sent_ids_file):
    with open(sent_ids_file, 'r') as f:
        sent_ids = set(line.strip() for line in f.readlines())
else:
    sent_ids = set()

while True:
    df = pd.read_csv(csv_file)
    new_rows = 0
    
    for _, row in df.iterrows():
        customer_id = str(row['customer_id'])
        if customer_id not in sent_ids:
            data = row.to_dict()
            producer.send(KAFKA_TOPIC, value=data)
            time.sleep(0.03)
            sent_ids.add(customer_id)
            new_rows += 1
            print(f"Ligne envoyée: {data}")
            time.sleep(0.05)  # petite pause pour Kafka
    
    producer.flush()
    
    # Sauvegarder les IDs envoyés
    with open(sent_ids_file, 'w') as f:
        for cid in sent_ids:
            f.write(f"{cid}\n")
    
    if new_rows == 0:
        print("Aucune nouvelle ligne à envoyer.")
    else:
        print(f"{new_rows} nouvelles lignes envoyées.")
    time.sleep(10)  # vérifier toutes les 10 secondes
