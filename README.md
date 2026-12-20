# IoT Network Anomaly Detection Using Machine Learning

A machine learning-based network intrusion detection system that classifies network traffic as **BENIGN** or **ATTACK** using a Random Forest classifier trained on the CIC-IDS2017 dataset.

The project combines network traffic preprocessing, feature analysis, model evaluation, and an interactive Streamlit dashboard for intrusion detection.

## Project Overview

Network intrusion detection is essential for identifying potentially malicious traffic and protecting connected systems. This project explores a machine learning approach to binary network traffic classification.

The model uses 78 network traffic features to identify suspicious activity. A configurable decision threshold is used to balance attack detection and false alarms.

## Key Features

- Network traffic preprocessing and data cleaning.
- Handling missing values, infinite values, and invalid negative measurements.
- Duplicate and conflicting feature-vector analysis.
- Binary classification using Random Forest.
- Capture-based training, validation, and testing.
- Decision threshold analysis.
- Feature importance analysis.
- Interactive Streamlit dashboard.
- CSV upload and downloadable prediction reports.
- Confusion matrix and model performance visualization.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Visualization | Plotly, Matplotlib |
| Dashboard | Streamlit |
| Model Persistence | Joblib |
| Dataset | CIC-IDS2017 |

## Dataset

**CIC-IDS2017** is used for training and evaluating the intrusion detection model.

The dataset contains labelled network traffic representing benign activity and several attack categories, including:

- DDoS
- DoS
- PortScan
- FTP-Patator
- SSH-Patator
- Bot
- Web Attacks
- Infiltration
- Heartbleed

The project uses 78 numerical network traffic features.

Dataset source: [Canadian Institute for Cybersecurity – CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html)

## Data Preprocessing

The preprocessing workflow includes:

1. Loading and combining the eight original CSV files.
2. Standardizing column names and attack labels.
3. Converting feature columns to numeric values.
4. Handling missing and infinite values.
5. Investigating duplicate network traffic feature vectors.
6. Removing records with conflicting labels for identical feature vectors.
7. Investigating invalid negative values in selected traffic measurements.
8. Preparing the final binary classification dataset.

After preprocessing and filtering, the revised dataset contained **2,821,095 records**.

The final modelling dataset contained 78 features and a binary target:

- `BENIGN`
- `ATTACK`

## Model Development

**Algorithm:** Random Forest Classifier

The model was trained using a stratified sample of 500,000 records.

| Parameter | Value |
|---|---:|
| Number of estimators | 200 |
| Maximum depth | 20 |
| Minimum samples split | 5 |
| Minimum samples leaf | 2 |
| Class weight | Balanced |
| Random state | 42 |

### Capture-Based Evaluation

To examine generalization across different capture files:

- **Training data:** Six CIC-IDS2017 capture files.
- **Validation data:** Tuesday capture.
- **Held-out test data:** Wednesday capture.

The decision threshold was selected using the validation capture, with emphasis on attack recall.

**Selected threshold: 0.002**

## Model Performance

The following results were obtained on the held-out Wednesday capture:

| Metric | Result |
|---|---:|
| Accuracy | 93.26% |
| Precision | 87.58% |
| Recall | 94.69% |
| F1-score | 90.99% |
| F2-score | 93.17% |
| ROC-AUC | 0.9804 |
| PR-AUC | 0.9715 |

### Confusion Matrix

| Actual / Predicted | BENIGN | ATTACK |
|---|---:|---:|
| BENIGN | 406,457 | 33,157 |
| ATTACK | 13,117 | 233,732 |

The model achieved 94.69% attack recall at the selected operating threshold.

The results also demonstrate a trade-off between attack detection and false-positive alerts.

**Evaluation limitation:** This is a held-out capture evaluation within CIC-IDS2017, not validation on an independent external network or a live IoT deployment.

## Feature Importance

The leading features identified by the trained Random Forest include:

1. Fwd Packet Length Mean
2. Fwd Packet Length Max
3. Subflow Fwd Bytes
4. Avg Fwd Segment Size
5. Init_Win_bytes_forward
6. Total Length of Fwd Packets
7. Average Packet Size
8. Packet Length Variance
9. Init_Win_bytes_backward
10. Max Packet Length

These scores represent impurity-based feature importance and indicate how the model uses the available traffic features. They should not be interpreted as causal relationships.

## Interactive Dashboard

The Streamlit dashboard provides two main sections.

### 1. Intrusion Detection

- Upload labelled or unlabelled network traffic CSV files.
- Validate the required 78 input features.
- Classify records as BENIGN or ATTACK.
- Display detection summaries.
- Visualize traffic distribution and attack probabilities.
- Filter predictions.
- Download detection reports.

### 2. Model Performance

- Classification performance metrics.
- Confusion matrix.
- False-positive and false-negative analysis.
- Decision threshold comparison.
- Top 20 feature importance visualization.

The attack-category analysis uses original dataset labels when available. The deployed binary classifier itself does not predict individual attack categories.

## Project Structure

```text
IoT-Network-Anomaly-Detection/
│
├── models/
│   ├── random_forest_model.pkl
│   └── model_config.pkl
│
├── notebooks/
│   └── 01_data_preprocessing.ipynb
│
├── app.py
├── evaluation.py
├── predict.py
├── requirements.txt
├── README.md
└── .gitignore
```

The raw and processed datasets are excluded from version control and must be obtained separately.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/karreem-unnisa/IoT-Network-Anomaly-Detection.git
cd IoT-Network-Anomaly-Detection
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the dashboard

```bash
python -m streamlit run app.py
```

Open the local dashboard at:

```text
http://localhost:8501
```

### 4. Upload network traffic data

Upload a CSV containing all 78 required model features and run intrusion detection.

## Future Improvements

- Multiclass attack classification.
- Evaluation on additional independent network datasets.
- Improved handling of false-positive detections.
- Real-time network traffic ingestion.
- Integration with IoT network monitoring environments.
- Model explainability using SHAP.
- Model monitoring and drift detection.

## Disclaimer

This project is developed for educational and research purposes. Its evaluation is based on CIC-IDS2017 and should not be interpreted as proof of production readiness or effectiveness on live IoT networks.
