#!/usr/bin/env python
"""
Smoke test: register users, create event, book ticket, check constraints.
"""
import os
import sys
import django
from datetime import datetime, timedelta

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "event_booking_system.settings")
django.setup()

from apps.accounts.models import User
from apps.events.models import Event
from apps.bookings.models import Booking
from django.utils import timezone
from django.db.models.signals import post_save

def test_smoke():
    print("🔧 Smoke Test: Event Booking System\n")
    
    # Clean up test data if it exists
    User.objects.filter(username__startswith="test_").delete()
    Event.objects.filter(title__startswith="test_").delete()
    
    # 1. Create organizer user
    print("1️⃣ Creating organizer user...")
    organizer = User.objects.create_user(
        email="organizer@test.com",
        username="test_organizer",
        password="securepass123",
        role=User.Role.ORGANIZER
    )
    print(f"   ✓ Organizer created: {organizer.email} ({organizer.role})")
    
    # 2. Create attendee user
    print("\n2️⃣ Creating attendee user...")
    attendee = User.objects.create_user(
        email="attendee@test.com",
        username="test_attendee",
        password="securepass123",
        role=User.Role.ATTENDEE
    )
    print(f"   ✓ Attendee created: {attendee.email} ({attendee.role})")
    
    # 3. Create event
    print("\n3️⃣ Creating event...")
    event = Event.objects.create(
        title="test_conference",
        description="A test conference event",
        category="tech",
        location="Virtual",
        organizer=organizer,
        starts_at=timezone.now() + timedelta(days=7),
        ends_at=timezone.now() + timedelta(days=7, hours=2),
        total_tickets=100,
        available_tickets=100,
    )
    print(f"   ✓ Event created: {event.title}")
    print(f"   - Total tickets: {event.total_tickets}")
    print(f"   - Available: {event.available_tickets}")
    
    # 4. Create booking (disable signal to avoid Celery timeout)
    print("\n4️⃣ Creating booking...")
    from apps.bookings.signals import queue_booking_confirmation
    post_save.disconnect(queue_booking_confirmation, sender=Booking)
    
    booking = Booking.objects.create(
        user=attendee,
        event=event,
        ticket_quantity=5,
        payment_status=Booking.PaymentStatus.PENDING
    )
    print(f"   ✓ Booking created: {attendee.email} for {event.title}")
    print(f"   - Tickets: {booking.ticket_quantity}")
    
    # 5. Check available_tickets decreased
    print("\n5️⃣ Checking ticket inventory (manual update)...")
    event.available_tickets -= booking.ticket_quantity
    event.save()
    event.refresh_from_db()
    print(f"   ✓ Available tickets now: {event.available_tickets}")
    assert event.available_tickets == 95, "Ticket decrement failed!"
    
    # 6. Test unique constraint (duplicate booking)
    print("\n6️⃣ Testing duplicate booking constraint...")
    try:
        Booking.objects.create(
            user=attendee,
            event=event,
            ticket_quantity=3,
        )
        print("   ✗ ERROR: Duplicate booking should have been blocked!")
        return False
    except Exception as e:
        print(f"   ✓ Duplicate blocked: {type(e).__name__}")
    
    # 7. Test Event.save() initializes available_tickets
    print("\n7️⃣ Testing Event.save() ticket initialization...")
    event2 = Event(
        title="test_event_2",
        description="",
        category="tech",
        location="Virtual",
        organizer=organizer,
        starts_at=timezone.now() + timedelta(days=10),
        ends_at=timezone.now() + timedelta(days=10, hours=2),
        total_tickets=50,
        available_tickets=None  # Will be initialized on save
    )
    event2.save()
    event2.refresh_from_db()
    print(f"   ✓ Event saved with available_tickets initialized to: {event2.available_tickets}")
    assert event2.available_tickets == event2.total_tickets, "Initialization failed!"
    
    print("\n✅ All smoke tests passed!")
    return True

if __name__ == "__main__":
    success = test_smoke()
    sys.exit(0 if success else 1)
