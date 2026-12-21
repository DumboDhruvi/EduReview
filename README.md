# EduReview

[![CI](https://github.com/DumboDhruvi/EduReview/actions/workflows/ci.yml/badge.svg)](https://github.com/DumboDhruvi/EduReview/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg)](https://www.python.org/downloads/)
[![Django 5.1](https://img.shields.io/badge/Django-5.1-092E20.svg)](https://www.djangoproject.com/)
[![Pages](https://img.shields.io/badge/docs-GitHub%20Pages-0ea5e9.svg)](https://dumbodhruvi.github.io/EduReview/)

A Django web platform for discovering, rating, and discussing **NPTEL & university courses**. Students can search by course title, subject, or institution, read verified peer reviews, and participate in course discussions.

---

## Features

- **Multi-Mode Course Search**: Filter courses by title, subject, or educational institution (`institute`).
- **Course Detail Pages**: Displays instructor, duration, exam schedule, fee, average star rating, external NPTEL link, reviews, and discussions.
- **User Accounts & Auth Guards**: Sign up, log in, and log out; posting reviews or discussions requires authentication.
- **Demo & Excel Data Loaders**: Load sample courses offline with `python manage.py ld`, or import NPTEL spreadsheets with `python manage.py load_data --path ...`.
- **Admin Dashboard**: Full Django admin management for `Course`, `Subject`, `Institute`, `Review`, and `Discussion`.
- **Offline-First SQLite Default**: Works out of the box with zero external API keys or database servers required.

---

## Project Structure

```text
EduReview/
├── course/
│   ├── management/commands/
│   │   ├── ld.py            # Idempotent sample data seeder
│   │   ├── load_data.py     # Excel NPTEL course importer
│   │   └── database.xlsx    # Bundled sample spreadsheet
│   ├── migrations/          # Django database migrations
│   ├── static/css/styles.css # Responsive stylesheet
│   ├── templates/           # base, home, search, course_detail, login, signup
│   ├── admin.py             # Admin registrations
│   ├── forms.py             # SignUp, Login, Review, Discussion forms
│   ├── models.py            # Subject, Institute, Course, Review, Discussion
│   ├── tests.py             # Django TestCase suite
│   ├── urls.py              # Course app routes
│   └── views.py             # Request handlers
├── eduReview/
│   ├── settings.py          # Env-driven Django configuration
│   └── urls.py              # Root URL router
├── docs/index.html          # GitHub Pages landing page
├── .github/workflows/ci.yml # CI workflow (ruff + manage.py check + test)
├── manage.py
├── requirements.txt
├── .env.example
├── CHANGELOG.md
└── LICENSE
```

---

## Quickstart

### 1. Install Dependencies

```bash
git clone https://github.com/DumboDhruvi/EduReview.git
cd EduReview
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Migrate & Load Sample Data

```bash
python manage.py migrate
python manage.py ld
```

To import from the bundled Excel dataset instead:

```bash
python manage.py load_data
```

### 3. Run the Server

```bash
python manage.py runserver
```

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

---

## Configuration

Copy `.env.example` and export variables as needed:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | dev fallback string | Secret key (always override in production). |
| `DJANGO_DEBUG` | `true` | Enable Django debug mode (`true`/`false`). |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,testserver` | Comma-separated allowed hostnames. |
| `DJANGO_DB_PATH` | `db.sqlite3` | Optional override path for SQLite database. |
| `EDUREVIEW_DEMO_USER` | `demo_student` | Username created by `manage.py ld`. |
| `EDUREVIEW_DEMO_PASSWORD` | unusable password | Optional password for the seeded demo user. |

---

## Running Tests & Lint

```bash
pip install ruff
ruff check --select E,F,W --ignore E501 course eduReview manage.py
python manage.py check
python manage.py test --verbosity=2
```

---

## Documentation & Changelog

- Documentation site: [https://dumbodhruvi.github.io/EduReview/](https://dumbodhruvi.github.io/EduReview/)
- Changelog: [CHANGELOG.md](CHANGELOG.md)

---

## License

This project is licensed under the [MIT License](LICENSE).
