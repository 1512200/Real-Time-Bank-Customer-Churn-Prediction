import pandas as pd 
import psycopg2
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix,roc_auc_score
import joblib
import os

conn=psycopg2.connect(
    dbname="bank_dw",
    user="admin",
    password="admin",
    host="postgres",
    port="5432"
)

query = "SELECT * FROM customer_churn;"
df = pd.read_sql(query, conn)
conn.close()

print("shape des données:",df.shape)
print(df.head())


# Préparation des données
if 'customer_id' in df.columns:
    df=df.drop(columns=['customer_id'])

X=df.drop(columns=['churn'])
y=df['churn']

# Encodage des variables catégorielles
label_encoders = {}
for col in X.select_dtypes(include=['object']).columns:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col])
    label_encoders[col] = le

# Normalisation des données
scaler=StandardScaler()
X_scaled=scaler.fit_transform(X)

# Séparation des données en ensembles d'entraînement et de test
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42,stratify=y)


# Entraînement du modèle
model=RandomForestClassifier(
    n_estimators=300,
    max_depth=12,
    min_samples_split=5,
    random_state=42
)
model.fit(X_train,y_train)

# Évaluation du modèle
y_pred=model.predict(X_test)
y_prob=model.predict_proba(X_test)[:,1]

import json
with open("feature_names.json", "w") as f:
    json.dump(list(X.columns), f)


print("Accuracy:",accuracy_score(y_test,y_pred))
print("Classification Report:\n",classification_report(y_test,y_pred))  
print("Confusion Matrix:\n",confusion_matrix(y_test,y_pred))
print("roc_auc_score:",roc_auc_score(y_test,y_prob))

# Sauvegarde du modèle et des préprocesseurs
save_dir = "/app/ML"
os.makedirs(save_dir, exist_ok=True)
joblib.dump(model, os.path.join(save_dir, "logistic_regression_model.pkl"))
joblib.dump(scaler, os.path.join(save_dir, "scaler.pkl"))
joblib.dump(label_encoders, os.path.join(save_dir, "label_encoders.pkl"))

print("Modèle et préprocesseurs sauvegardés.")