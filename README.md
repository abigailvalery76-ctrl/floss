# Salon Payment System

A Django application for managing payments for a salon offering sisterlocs and nails services using M-Pesa STK Push.

## Features

- Service management
- Appointment booking
- M-Pesa STK Push payment integration
- Payment status tracking

## Setup

1. Install dependencies: `pip install django django-daraja`
2. Configure M-Pesa credentials in `salon_payments/settings.py`
3. Run migrations: `python manage.py migrate`
4. Create services via admin or shell
5. Run server: `python manage.py runserver`

## Usage

- Visit home page to see services
- Book appointment and initiate payment
- M-Pesa callback updates payment status

## Note

Replace placeholder M-Pesa credentials with actual ones for production.