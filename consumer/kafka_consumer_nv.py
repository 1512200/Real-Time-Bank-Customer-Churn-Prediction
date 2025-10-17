import json
import psycopg2
from kafka import KafkaConsumer
import joblib
import pandas as pd


KAFKA_TOPIC='new_customers'
KAFKA_BROKER=['kafka:9092']

conn=psycopg2.connect(
    dbname="bank_dw",
    user="admin",
    password="admin",
    host="postgres",
    port="5432"
)

cursor=conn.cursor()

model=joblib.load("C:/Users/DELL/Desktop/bank_customer_churn/ML/logistic_regression_model.pkl")
scaler=joblib.load("C:/Users/DELL/Desktop/bank_customer_churn/ML/scaler.pkl")
label_encoders=joblib.load("C:/Users/DELL/Desktop/bank_customer_churn/ML/label_encoders.pkl")

with open("C:/Users/DELL/Desktop/bank_customer_churn/ML/feature_names.json",'r') as f:
    expected_features=json.load(f)


consumer=KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=KAFKA_BROKER,
    value_deserializer=lambda x: json.loads(x.decode('utf-8')),
    api_version=(2,5,0),
    
)

print("Démarrage du consommateur Kafka...")

for message in consumer:
    data=message.value
    print(f"Données reçues: {data}")
    df=pd.DataFrame([data])
    customer_id = df.get('customer_id', [None])[0]
    if 'customer_id' in df.columns:
        df = df.drop(columns=['customer_id'])

    if 'churn' in df.columns:
        df=df.drop(columns=['churn'])
    
    for col, encoder in label_encoders.items():
        if col in df.columns:
            try:
                df[col]=encoder.inverse_transform(df[col])
            except Exception as e:
                df[col] = [0]
        else:
            df[col] = [0]
          
    
    for col in expected_features:
        if col not in df.columns:
            df[col] = [0]

    df=df[expected_features]
    df_scaled=scaler.transform(df)
    
    churn_pred=model.predict(df_scaled)[0]
    churn_prob=model.predict_proba(df_scaled)[0][1]

    print(f"→ Prédiction churn = {churn_pred} | probabilité = {churn_prob:.2f}")


    cursor.execute("""INSERT INTO predicted_churn (
            customer_id, credit_score, country, gender, age, tenure, balance, 
            products_number, credit_card, active_member, estimated_salary, 
            churn_predicted, churn_probability
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        data.get('customer_id'),
        data.get('credit_score'),
        data.get('country'),
        data.get('gender'),
        data.get('age'),
        data.get('tenure'),
        data.get('balance'),
        data.get('products_number'),
        data.get('credit_card'),
        data.get('active_member'),
        data.get('estimated_salary'),
        int(churn_pred),
        float(churn_prob)
    ))

    conn.commit()
    print("Données insérées dans la base de données.")