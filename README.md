# 🏦 Real-Time Bank Customer Churn Prediction

This project implements an **end-to-end real-time data pipeline** for detecting customer churn in a banking context.

##  Overview
- **Data Source:** Simulated banking transactions
- **Streaming:** Apache Kafka (Producer & Consumer)
- **Storage:** PostgreSQL
- **Machine Learning:** Churn prediction model (Logistic Regression)
- **Visualization:** Power BI dashboard

##  Technologies
- Python (Pandas, Scikit-learn)
- Apache Kafka
- PostgreSQL
- Docker & Docker Compose
- Power BI

## Architecture du Projet : Double Pipeline (Batch & Streaming)
#### Pipeline 1 — Entraînement (Batch / Offline)
**Source** : fichier CSV contenant la colonne churn (étiquette cible).
Cette étape consiste à entraîner le modèle de machine learning sur des données historiques.

Étapes principales :

- Prétraitement des données (encodage, normalisation, nettoyage, etc.)

- Entraînement d’un modèle de classification (ex. : Régression Logistique)

- Évaluation et sauvegarde du modèle sous format .pkl

👉 Cette partie représente le pipeline d’apprentissage (training), exécuté de manière batch sur des données statiques.

#### Pipeline 2 — Prédiction (Streaming / Online)

**Source** : flux de données en temps réel provenant de Kafka (clients simulés, sans la colonne churn).

Fonctionnement du Consumer Kafka :

- Lecture de chaque message entrant depuis le topic Kafka

- Application des mêmes transformations que durant l’entraînement

- Chargement du modèle pré-entraîné .pkl

- Prédiction du risque de churn : model.predict(...)

- Envoi des résultats vers PostgreSQL (ou Power BI pour visualisation)

👉 Cette partie illustre le pipeline d’inférence en temps réel, où le modèle tourne effectivement “en production”.
