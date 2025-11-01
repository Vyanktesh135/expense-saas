# Expense SaaS (Django MVP)

Minimal expense submission + approval workflows by job title.

## Quickstart
```bash
python -m venv .venv
. .venv/Scripts/activate   # Windows; or source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
cp .env.example .env       # fill values as needed
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

/login/ – Log in

/expenses/new/ – Submit expense

/expenses/mine/ – My expenses

/approvals/queue/ – Approver queue
