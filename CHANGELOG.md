# Changelog

All notable changes to **EduReview** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-21

### Added
- **Environment-based Django Settings** (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_DB_PATH`) with `.env.example`.
- **Responsive UI Refresh**: Unified `base.html` layout and modernized `course/static/css/styles.css` across home, search, course detail, login, and signup pages.
- **Automated Test Suite** (`course/tests.py`) covering models, auth flow, all 3 search modes, review/discussion submissions, auth guards, and idempotent demo seeding.
- **GitHub Actions CI** (`.github/workflows/ci.yml`) running `ruff`, `manage.py check`, and `manage.py test` on Python 3.11 & 3.12.
- **Documentation & Pages**: Complete `README.md`, `CHANGELOG.md`, and `docs/index.html` landing page for GitHub Pages.
- Registered `Review` and enhanced `Course` / `Discussion` admin views in `course/admin.py`.

### Fixed
- Fixed `FieldError` in `search()` institution mode (`institution__name__icontains` → `institute__name__icontains`).
- Added authentication guard on `course_detail()` POST requests and stored `request.user.username` explicitly for `Discussion.user`.
- Fixed `TemplateDoesNotExist` in `login.html` and `signup.html` (`course/base.html` → `base.html`).
- Fixed `search.html` to render the ManyToMany `course.subjects.all` tags instead of non-existent `course.subject.name`.
- Replaced hardcoded Windows path in `load_data.py` with relative `Path(__file__).resolve().parent / "database.xlsx"` and added `--path` CLI flag.
- Updated `ld.py` demo seeder to match current models, run idempotently, and avoid hardcoded passwords.
- Cleaned stray markdown fence in `.gitignore`.
