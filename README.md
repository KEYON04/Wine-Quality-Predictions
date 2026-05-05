# Wine Quality Prediction (ML + Dashboard)

This project trains a machine learning model to predict **wine quality** from physicochemical properties, and provides a **Django web dashboard** for users to make predictions.

## What you get

- `src/train.py`: downloads the dataset, trains a model, and saves it to `artifacts/`
- `web/`: a Django web app for users to input features and get a predicted quality score

## Setup

Create a virtual environment (recommended) and install dependencies:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Train the model

```bash
python -m src.train --data-dir data --wine-type both --out-dir artifacts
```

This will download the UCI Wine Quality datasets (red + white) and save:

- `artifacts/wine_quality_model.joblib`
- `artifacts/metrics.json`
- `artifacts/feature_schema.json`

## Run the dashboard

```bash
python web/manage.py migrate
python web/manage.py runserver
```

Then open the site locally and use the prediction form.

