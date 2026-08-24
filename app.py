from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Hold duration
HOLD_TTL_MINUTES = 10


# Simple in-memory seat database
seats = {
    "A1": {
        "status": "available",
        "held_until": None
    },
    "A2": {
        "status": "available",
        "held_until": None
    },
    "A3": {
        "status": "available",
        "held_until": None
    },
    "A4": {
        "status": "available",
        "held_until": None
    }
}


class SeatRequest(BaseModel):
    seat_number: str


def release_expired_holds():
    """Make expired seats available again."""

    now = datetime.now()

    for seat in seats.values():

        if (
            seat["status"] == "held"
            and seat["held_until"] is not None
            and seat["held_until"] <= now
        ):
            seat["status"] = "available"
            seat["held_until"] = None


@app.get("/seats")
def get_seats():

    # Release expired seats before showing the seat map
    release_expired_holds()

    return seats


@app.post("/hold")
def hold_seat(request: SeatRequest):

    # First release old expired holds
    release_expired_holds()

    seat_number = request.seat_number

    # Check whether seat exists
    if seat_number not in seats:
        raise HTTPException(
            status_code=404,
            detail="Seat does not exist"
        )

    seat = seats[seat_number]

    # Check availability
    if seat["status"] != "available":
        raise HTTPException(
            status_code=409,
            detail="Seat is not available"
        )

    # Put seat on hold
    seat["status"] = "held"

    seat["held_until"] = (
        datetime.now()
        + timedelta(minutes=HOLD_TTL_MINUTES)
    )

    return {
        "message": f"Seat {seat_number} held successfully",
        "held_until": seat["held_until"],
        "ttl_minutes": HOLD_TTL_MINUTES
    }
