"""
pickleball_tools.py

This module simulates a simple in-memory pickleball court booking system.
It provides two main tools for the HostAgent:
1. list_court_availabilities: Check which time slots are free or booked.
2. book_pickleball_court: Reserve a court for a specific time.

Key Concepts for Beginners:
- In-memory storage: Data is stored in a Python dictionary for simplicity.
- Slots: Each day has hourly slots (08:00 to 20:00) that can be booked.
- Validation: Functions check date/time formats and availability before booking.
"""

from datetime import date, datetime, timedelta
from typing import Dict

# -----------------------------------------------
# In-memory database for court schedules
# COURT_SCHEDULE maps each date (YYYY-MM-DD) to a dictionary of time slots.
# Each time slot can either be "unknown" (available) or a reservation name (booked).
# Example:
# {
#     "2025-12-10": {
#         "08:00": "unknown",
#         "09:00": "Alice",
#         "10:00": "unknown"
#     }
# }
# -----------------------------------------------
COURT_SCHEDULE: Dict[str, Dict[str, str]] = {}


def generate_court_schedule():
    """
    Initializes a schedule for the next 7 days.
    Each day has hourly slots from 8:00 to 20:00 (8 AM to 8 PM).
    All slots are initially marked as "unknown" (available).
    """
    global COURT_SCHEDULE
    today = date.today()
    possible_times = [f"{h:02}:00" for h in range(8, 21)]  # 08:00 to 20:00

    for i in range(7):
        current_date = today + timedelta(days=i)
        date_str = current_date.strftime("%Y-%m-%d")
        # Initialize each slot as available
        COURT_SCHEDULE[date_str] = {time: "unknown" for time in possible_times}


# Initialize schedule when module is imported
generate_court_schedule()


def list_court_availabilities(date: str) -> dict:
    """
    Lists available and booked slots for a given date.

    Args:
        date (str): Date in YYYY-MM-DD format.

    Returns:
        dict: Contains status, message, available slots, and booked slots.
    """
    # Validate date format
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date format. Please use YYYY-MM-DD.",
        }

    daily_schedule = COURT_SCHEDULE.get(date)
    if not daily_schedule:
        # If date is not in the schedule, court is closed
        return {
            "status": "success",
            "message": f"The court is not open on {date}.",
            "schedule": {},
        }

    # Separate available slots from booked slots
    available_slots = [time for time, party in daily_schedule.items() if party == "unknown"]
    booked_slots = {time: party for time, party in daily_schedule.items() if party != "unknown"}

    return {
        "status": "success",
        "message": f"Schedule for {date}.",
        "available_slots": available_slots,
        "booked_slots": booked_slots,
    }


def book_pickleball_court(
    date: str, start_time: str, end_time: str, reservation_name: str
) -> dict:
    """
    Books a pickleball court for a specified date and time range.

    Args:
        date (str): YYYY-MM-DD
        start_time (str): HH:MM (e.g., "08:00")
        end_time (str): HH:MM (e.g., "10:00")
        reservation_name (str): Name for the reservation (user/agent)

    Returns:
        dict: Confirmation of booking or error message.
    """
    # Validate date and time formats
    try:
        start_dt = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
        end_dt = datetime.strptime(f"{date} {end_time}", "%Y-%m-%d %H:%M")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date or time format. Please use YYYY-MM-DD and HH:MM.",
        }

    # Ensure start_time is before end_time
    if start_dt >= end_dt:
        return {"status": "error", "message": "Start time must be before end time."}

    # Check if the date exists in the schedule
    if date not in COURT_SCHEDULE:
        return {"status": "error", "message": f"The court is not open on {date}."}

    if not reservation_name:
        return {"status": "error", "message": "Cannot book a court without a reservation name."}

    # Determine which slots need to be booked
    required_slots = []
    current_time = start_dt
    while current_time < end_dt:
        required_slots.append(current_time.strftime("%H:%M"))
        current_time += timedelta(hours=1)

    # Check if any required slot is already booked
    daily_schedule = COURT_SCHEDULE.get(date, {})
    for slot in required_slots:
        if daily_schedule.get(slot, "booked") != "unknown":
            party = daily_schedule.get(slot)
            return {
                "status": "error",
                "message": f"The time slot {slot} on {date} is already booked by {party}.",
            }

    # Book all required slots
    for slot in required_slots:
        COURT_SCHEDULE[date][slot] = reservation_name

    return {
        "status": "success",
        "message": f"Success! The pickleball court has been booked for {reservation_name} "
                   f"from {start_time} to {end_time} on {date}.",
    }
