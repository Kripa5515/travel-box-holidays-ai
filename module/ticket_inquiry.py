
from typing import Optional


def create_ticket_inquiry(
    travel_mode: str,
    source_city: str,
    destination_city: str,
    journey_date: str,
    passengers: int,
    return_date: Optional[str] = None,
    contact_number: Optional[str] = None
) -> str:

    """
    Create a ticket inquiry summary.
    This function does not book or issue tickets.
    """

    allowed_modes = ["flight", "train", "bus"]

    travel_mode = travel_mode.strip().lower()

    if travel_mode not in allowed_modes:
        return "Please select flight, train, or bus."

    if not source_city or not destination_city:
        return "Please provide source and destination cities."

    if passengers < 1:
        return "Passenger count must be at least 1."

    if not journey_date:
        return "Please provide your journey date."

    summary = f"""
    Ticket Inquiry Summary

    Travel Mode: {travel_mode.title()}
    From: {source_city}
    To: {destination_city}
    Journey Date: {journey_date}
    Return Date: {return_date or 'Not specified'}
    Passengers: {passengers}
    Contact Number: {contact_number or 'Not provided'}

    Status: Inquiry prepared.
    Note: This is not a confirmed booking.
    TravelBox team will contact you regarding availability and pricing.
    """

    return summary.strip()
