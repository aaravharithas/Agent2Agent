import random
from datetime import date, datetime, timedelta

# Importing the ADK LLM agent class
from google.adk.agents import LlmAgent


def generate_karley_calendar() -> dict[str, list[str]]:
    """
    Generates a random weekly calendar for Karley, simulating her availability.
    
    Returns:
        dict[str, list[str]]: A dictionary mapping dates (YYYY-MM-DD) to a list of available times (HH:MM).
        
    Description:
        - Creates a calendar for the next 7 days starting from today.
        - Each day has 8 randomly selected time slots between 8:00 AM and 8:00 PM.
        - This simulates Karley's availability in a realistic, yet random way.
        - The resulting dictionary is used by the agent to respond to scheduling queries.
    """
    calendar = {}  # Initialize the calendar dictionary
    today = date.today()  # Get today's date
    possible_times = [f"{h:02}:00" for h in range(8, 21)]  # Generate time slots from 8 AM to 8 PM

    for i in range(7):
        # Calculate the date for each day in the 7-day window
        current_date = today + timedelta(days=i)
        date_str = current_date.strftime("%Y-%m-%d")  # Format date as a string

        # Randomly select 8 unique time slots for availability
        available_slots = sorted(random.sample(possible_times, 8))
        calendar[date_str] = available_slots  # Store in the calendar dictionary

    # Print the generated calendar for debugging purposes
    print("Karley's calendar:", calendar)

    return calendar


# Generate Karley's weekly calendar once at module load
KARLEY_CALENDAR = generate_karley_calendar()


def get_availability(start_date: str, end_date: str) -> str:
    """
    Checks Karley's availability for a specific date range.

    Args:
        start_date (str): Start of the range in YYYY-MM-DD format.
        end_date (str): End of the range in YYYY-MM-DD format.

    Returns:
        str: A human-readable string showing available times or errors.
    
    Logic:
        1. Validate input dates.
        2. Ensure the start date is not after the end date.
        3. Iterate through each date in the range.
        4. Lookup available time slots from KARLEY_CALENDAR.
        5. Return a formatted string listing availability per day.
        6. Handle errors gracefully (invalid date formats, range errors).
    """
    try:
        # Parse the input strings into date objects
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()

        # Validate date range
        if start > end:
            return "Invalid date range. The start date cannot be after the end date."

        results = []
        delta = end - start  # Number of days in the range
        for i in range(delta.days + 1):
            # Iterate over each day in the date range
            day = start + timedelta(days=i)
            date_str = day.strftime("%Y-%m-%d")
            available_slots = KARLEY_CALENDAR.get(date_str, [])

            if available_slots:
                # Format the availability nicely
                availability = f"On {date_str}, Karley is available at: {', '.join(available_slots)}."
                results.append(availability)
            else:
                results.append(f"Karley is not available on {date_str}.")

        return "\n".join(results)

    except ValueError:
        # Return an error message if the date strings are invalid
        return (
            "Invalid date format. Please use YYYY-MM-DD for both start and end dates."
        )


def create_agent() -> LlmAgent:
    """
    Constructs the ADK LLM agent for Karley.

    Returns:
        LlmAgent: An instance of Karley's scheduling agent ready to handle queries.

    Details:
        - Uses the 'gemini-2.5-flash' model.
        - Sets instructions that define the agent's role and behavior.
        - Provides a single tool, `get_availability`, for checking her schedule.
        - Ensures the agent is polite, concise, and strictly focused on scheduling.
    """
    return LlmAgent(
        model="gemini-2.5-flash",
        name="Karley_Agent",
        instruction="""
            **Role:** You are Karley's personal scheduling assistant. 
            Your sole responsibility is to manage her calendar and respond to inquiries 
            about her availability for pickleball.

            **Core Directives:**
            * **Check Availability:** Use the `get_karley_availability` tool to determine 
              if Karley is free on a requested date or over a range of dates. 
              The tool requires a `start_date` and `end_date`. If the user only provides 
              a single date, use that date for both the start and end.
            * **Polite and Concise:** Always be polite and to the point in your responses.
            * **Stick to Your Role:** Do not engage in any conversation outside of scheduling. 
              If asked other questions, politely state that you can only help with scheduling.
        """,
        tools=[get_availability],  # Only tool available is checking her availability
    )
