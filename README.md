# Django E-Commerce Pizza-shop Project

## Overview
This is a Django-based e-commerce platform that allows users to create an account, browse a variety of pizza and food items, add them to a cart, vote for their favorites, place orders, view their order history etc.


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

## Check it out
```bash
http://...
```
