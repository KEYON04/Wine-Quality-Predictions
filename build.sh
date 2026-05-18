#!/usr/bin/env bash
# Render.com build script (runs on Linux during deploy).
set -o errexit

echo "==> Installing Python dependencies..."
pip install -r requirements.txt

echo "==> Training ML model (skipped if already present)..."
if [ ! -f "artifacts/wine_quality_model.joblib" ]; then
  python -m src.train --data-dir data --wine-type both --out-dir artifacts
else
  echo "Model found at artifacts/wine_quality_model.joblib"
fi

echo "==> Collecting static files..."
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-temporary-build-key}"
export DJANGO_DEBUG="${DJANGO_DEBUG:-false}"
export ALLOWED_HOSTS="${ALLOWED_HOSTS:-localhost}"
python web/manage.py collectstatic --noinput

echo "==> Running database migrations..."
python web/manage.py migrate --noinput

echo "==> Build finished successfully."
