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
   - `DATABASE_URL`: the pooled connection string from your Neon dashboard. In Neon, open **Connect**, enable **Connection pooling**, and copy the connection string. It should use the pooled hostname (with `-pooler`) and SSL.
5. No Render disk is required for the database: Django uses Neon PostgreSQL whenever `DATABASE_URL` is set. The container runs migrations on startup. Use a Neon database/branch dedicated to this app.
6. If the Neon database is empty, load the initial catalog once by running these commands in the deployed service's shell:

   ```bash
   python manage.py loaddata fixtures/categories.json fixtures/ingredients.json fixtures/products.json
   ```

   Do not rerun fixtures after you start editing product data.
7. After creating the service, open **Settings → Deploy Hook** in Render. Add its URL to the GitHub repository as **Settings → Secrets and variables → Actions → New repository secret**, named `RENDER_DEPLOY_HOOK_URL`. Future successful pushes to `main` will publish the image and trigger a Render deployment.

The image's startup command binds Gunicorn to Render's `PORT`. The app uses `RENDER_EXTERNAL_HOSTNAME` for allowed hosts and HTTPS CSRF checks. GitHub Actions tests against a temporary PostgreSQL database; the GitHub-provided `GITHUB_TOKEN` publishes the image, so you do not need to add a separate GitHub token secret. `DATABASE_URL` and `DJANGO_SECRET_KEY` belong in Render's environment settings, not GitHub Actions.

Setting `DATABASE_URL` does not copy data from the local `db.sqlite3` into Neon. If you need to preserve data from SQLite, export and import it separately before switching production traffic. Do not load fixtures into a database that already contains this app's data.

The product images already tracked in this repository are included in the Docker image. User-uploaded media (for example, images uploaded later through Django admin) is still stored on Render's temporary filesystem and will not persist across redeploys. Use an object-storage service for persistent uploads if you need to change images after deployment.

## Run locally
```bash
docker build -t django-pizza .
docker run --rm -p 8000:8000 \
  -e DJANGO_DEBUG=True \
  -e DJANGO_SECRET_KEY=local-development-secret \
  django-pizza
```
