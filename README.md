# Wine Quality Prediction (ML + Dashboard)

This project trains a machine learning model to predict **wine quality** from physicochemical properties, and provides a **Django web dashboard** for users to make predictions.

## What you get

- `src/train.py` — trains a model and saves it to `artifacts/`
- `web/` — Django app (prediction form, auth, PDF reports, admin)
- `render.yaml` — one-click deploy to [Render](https://render.com)

## Local setup

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Train the model:

```bash
python -m src.train --data-dir data --wine-type both --out-dir artifacts
```

Run the site:

```bash
python web/manage.py migrate
python web/manage.py createsuperuser
python web/manage.py runserver
```

Open `http://127.0.0.1:8000/`

---
