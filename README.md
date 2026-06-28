# Event Booking & Management System

A Django REST Framework backend scaffold for event discovery, organizer event management, attendee booking, JWT authentication, and asynchronous booking confirmations.

## Included

- Custom user model with attendee and organizer roles
- Public event browsing and filtering
- Organizer-only event creation and ownership checks
- Attendee booking flow with ticket availability checks
- JWT auth endpoints via Simple JWT
- Celery task hook for booking confirmation emails
- Redis-ready async task configuration

## Setup

1. Create a virtual environment and install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and adjust values.

3. Run migrations:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. Create a superuser:

   ```bash
   python manage.py createsuperuser
   ```

5. Start the API:

   ```bash
   python manage.py runserver
   ```

## API Overview

- `POST /api/users/register/`
- `POST /api/token/`
- `POST /api/token/refresh/`
- `GET /api/events/`
- `POST /api/events/`
- `PUT /api/events/<id>/`
- `DELETE /api/events/<id>/`
- `POST /api/bookings/`
- `GET /api/bookings/my-tickets/`

## Notes

This scaffold uses SQLite by default for local development, but the settings are structured so you can switch to PostgreSQL via environment variables.
