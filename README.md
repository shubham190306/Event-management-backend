# Event Booking & Management System

A Django REST Framework backend scaffold for event discovery, organizer event management, attendee booking, JWT authentication, and asynchronous booking confirmations.

## Features

- Custom user model with attendee and organizer roles (email-based authentication)
- Public event browsing and filtering (by category, location, date)
- Organizer-only event creation, modification, and deletion
- Attendee booking flow with automatic ticket availability management
- JWT authentication (access tokens: 15 min, refresh tokens: 7 days)
- Asynchronous booking confirmation emails via Celery
- Redis-ready configuration for Celery broker and backend
- Database-level constraints to prevent invalid data (event timing, ticket counts)
- Automated ticket inventory updates via Django signals (prevents overbooking)
- Configurable security settings (HSTS, secure cookies, etc.) via environment variables
- SQLite by default, easy switch to PostgreSQL via environment variables
- RESTful API with filtering, searching, and ordering

## Setup

1. Create a virtual environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and adjust values (especially `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and database/email/Redis settings).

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

## API Endpoints

- `POST /api/users/register/` - User registration
- `POST /api/token/` - Obtain JWT token pair
- `POST /api/token/refresh/` - Refresh JWT access token
- `GET /api/events/` - List events (filterable by category, location, date; searchable)
- `POST /api/events/` - Create new event (organizer only)
- `GET /api/events/<id>/` - Retrieve event details
- `PUT /api/events/<id>/` - Update event (organizer only, owner)
- `PATCH /api/events/<id>/` - Partial update event (organizer only, owner)
- `DELETE /api/events/<id>/` - Delete event (organizer only, owner)
- `POST /api/bookings/` - Create booking (attendee only)
- `GET /api/bookings/my-tickets/` - List authenticated user's bookings

## Notes

- This scaffold uses SQLite by default for local development. To use PostgreSQL, set the `DATABASE_URL` environment variable (or individual `POSTGRES_*` variables).
- Email backend defaults to console in development; set `EMAIL_BACKEND` and related variables for production.
- Security features (HTTPS, HSTS, etc.) are disabled by default for development. Enable via environment variables in production (see `settings.py` for available settings).
- Ticket availability is automatically managed via Django signals when bookings are created or cancelled.