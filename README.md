Development of a Dedicated Website / E-Portal for Renewal of Licenses / Registration for MSEs

Tech Stack
- Backend: Django 5.x (Python)
- Frontend: HTML, CSS, Bootstrap 5
- Database: SQLite (default)
- Auth: Django auth

Project Structure
- Apps: `accounts`, `licenses`, `dashboard`, `notifications`, `contact`
- Templates in `templates/`, static files in `static/`, uploads in `media/`

Setup (Windows PowerShell)
1) Install dependencies

```bash
python -m pip install --upgrade pip
pip install "django>=5.1,<6.0"
```

2) Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

3) Seed demo data (creates admin and sample users)

```bash
python manage.py seed_demo
```

- Admin credentials: Admin / admin123
- Sample user: user1 / password123 (also user2/user3)

4) Run the server

```bash
python manage.py runserver
```

5) Visit
- Portal: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

Email
- Default uses console backend. Configure SMTP in `mse_portal/settings.py` by replacing the placeholders.

Features
- User registration, login, profile edit, password change
- Apply for new license, renew existing, upload documents
- Automatic license number generation (MSE + year + random digits) with auto issue/expiry dates
- View application status (Pending/Approved/Rejected)
- Admin can approve/reject in Django Admin; users and applications searchable
- Notifications/circulars management and homepage display
- Contact form stores messages and sends email (console)
- Dashboard for users and analytics for staff

Notes
- CSRF protection enabled by default
- File uploads stored in `media/`
- Bootstrap 5 included via CDN


