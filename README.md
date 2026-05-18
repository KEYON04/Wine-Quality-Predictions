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

## Deploy to Render (production)

Everything needed for hosting is already in the repo:

| File | Purpose |
|------|---------|
| `render.yaml` | Blueprint: web service + PostgreSQL |
| `build.sh` | Install deps, train model, collectstatic, migrate |
| `runtime.txt` | Python version |
| `web/wine_quality_web/settings.py` | Production env vars, WhiteNoise, Render host auto-config |

### Step 1 — Push to GitHub

```bash
git init
git add .
git commit -m "Wine Quality Prediction app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/wine-quality.git
git push -u origin main
```

### Step 2 — Deploy on Render

1. Go to [dashboard.render.com](https://dashboard.render.com)
2. Click **New** → **Blueprint**
3. Connect your GitHub repo
4. Render reads `render.yaml` and creates:
   - **wine-quality-web** (Django + Gunicorn)
   - **wine-quality-db** (PostgreSQL)
5. Click **Apply**

First deploy takes a few minutes (model training + migrations).

### Step 3 — Set email (password reset)

In Render → **wine-quality-web** → **Environment**:

| Variable | Value |
|----------|--------|
| `EMAIL_HOST_USER` | `louiskeyon04@gmail.com` |
| `EMAIL_HOST_PASSWORD` | Your [Gmail App Password](https://support.google.com/accounts/answer/185833) |

Save → service redeploys.

### Step 4 — Create admin user on Render

Render → **wine-quality-web** → **Shell**:

```bash
cd web
python manage.py createsuperuser
```

Then open `https://YOUR-SERVICE.onrender.com/admin/`

### Step 5 — Custom domain (optional)

1. Render → **wine-quality-web** → **Settings** → **Custom Domains**
2. Add your domain and follow DNS instructions
3. Add to **Environment**:
   - `ALLOWED_HOSTS` = `yourdomain.com,www.yourdomain.com,YOUR-SERVICE.onrender.com`
   - `CSRF_TRUSTED_ORIGINS` = `https://yourdomain.com,https://www.yourdomain.com`

---

## Architecture

```
Frontend (browser)     →  HTML/CSS in web/templates/ + web/static/
Backend (Django)       →  web/predictor/, web/accounts/
ML model               →  artifacts/wine_quality_model.joblib
Database (production)  →  PostgreSQL on Render
```

## Support

**Louis Keyon** — 0991292459 — louiskeyon04@gmail.com
