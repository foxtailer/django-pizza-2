# Django E-Commerce Pizza-shop Project

## Overview
This is a Django-based e-commerce platform that allows users to create an account, browse a variety of pizza and food items, add them to a cart, vote for their favorites, place orders, view their order history etc.

The interface is available in English and Russian using the language selector. Product and ingredient names and descriptions remain as entered in the database.

## Technology Stack
- **Backend**: Django (Python)
- **Frontend**: HTML, CSS, JavaScript (with Django templates)
- **Database**: SQLite (default) or PostgreSQL
- **Authentication**: Django's built-in authentication system

## Installation
```bash
git clone https://github.com/foxtailer/django-pizza-2.git
cd django-pizza-2

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 manage.py makemigrations users main carts
python3 manage.py migrate
python3 manage.py loaddata fixtures/categories.json
python3 manage.py loaddata fixtures/ingredients.json
python3 manage.py loaddata fixtures/products.json

python3 manage.py createsuperuser
python3 manage.py runserver
```

## Open in browser
```bash
http://127.0.0.1:8000/
```

## Deploy on Render

The GitHub Actions workflow runs Django checks and tests for pull requests and pushes to `main`. For successful pushes to `main`, it builds and publishes:

```text
ghcr.io/foxtailer/django-pizza-2:latest
```

It also publishes a commit-specific `sha-...` image tag. To use the image with Render:

1. Push this repository to GitHub and wait for the **Build and publish Docker image** workflow to succeed.
2. In GitHub, open the published package at **Packages** and set its visibility to **Public**. Alternatively, leave it private and add a GitHub Container Registry credential in Render with a GitHub username and a personal access token that can read packages.
3. In Render, choose **New → Web Service → Existing Image** and enter `ghcr.io/foxtailer/django-pizza-2:latest` as the **Image URL**.
4. Add these environment variables to the Render service:
   - `DJANGO_SECRET_KEY`: a new, private Django secret key.
   - `DJANGO_DEBUG`: `False`.
5. No database URL, Render Shell, or persistent disk is needed. The container automatically runs migrations and loads each catalog fixture when its corresponding SQLite table is empty.
6. After creating the service, open **Settings → Deploy Hook** in Render. Add its URL to the GitHub repository as **Settings → Secrets and variables → Actions → New repository secret**, named `RENDER_DEPLOY_HOOK_URL`. Future successful pushes to `main` will publish the image and trigger a Render deployment.

The image's startup command binds Gunicorn to Render's `PORT`. The app uses `RENDER_EXTERNAL_HOSTNAME` for allowed hosts and HTTPS CSRF checks. GitHub Actions tests against SQLite; the GitHub-provided `GITHUB_TOKEN` publishes the image, so you do not need to add a separate GitHub token secret.

The SQLite database is on Render's ephemeral filesystem. If Render replaces the instance or the service is redeployed, database changes can be lost; the startup process then creates a fresh database and automatically loads the fixtures again. This setup is suitable when resetting database edits is acceptable, but not for preserving registrations, orders, or admin changes.

Product images and other existing media files are included in the Docker image and served from there. Files uploaded after deployment are not persisted.

## Run locally
```bash
docker build -t django-pizza .
docker run --rm -p 8000:8000 \
  -e DJANGO_DEBUG=True \
  -e DJANGO_SECRET_KEY=local-development-secret \
  django-pizza
```
---
### Check it out: [>>>](https://django-pizza-2.onrender.com)
---