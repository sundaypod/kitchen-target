import random
from typing import Optional, Dict, Any

def is_valid_pnr(pnr: str) -> bool:
    """Checks if the PNR is a valid 10-digit string."""
    return len(pnr) == 10 and pnr.isdigit()

def generate_pnr_data(pnr: str) -> Dict[str, Any]:
    """
    Generates simulated PNR status data for a given PNR.
    In a real scenario, this would call an external API.
    """
    if not is_valid_pnr(pnr):
        raise ValueError("Invalid PNR provided.")

    # Deterministic simulated data generation seeded by PNR
    rng = random.Random(pnr)
    statuses = ["RAC confirmed", "Waitlist", "Confirmed"]
    train_names = ["Rajdhani Express", "Shatabdi Superfast", "Duronto Mail"]
    overall_status = rng.choice(statuses)

    if overall_status == "Confirmed":
        booking_status = "CNF/B2/45"
        current_status = "CNF/B2/45"
        prob = rng.randint(90, 100)
    elif overall_status == "RAC confirmed":
        booking_status = "RAC/12"
        current_status = "CNF/B4/22"
        prob = rng.randint(70, 95)
    else:
        wl_num = rng.randint(1, 30)
        booking_status = f"WL/{wl_num + 10}"
        current_status = f"WL/{wl_num}"
        prob = rng.randint(15, 65)

    num_passengers = rng.randint(1, 3)
    passengers = [
        {
            "passenger_number": i + 1,
            "booking_status": booking_status,
            "current_status": current_status,
        }
        for i in range(num_passengers)
    ]

    return {
        "pnr": pnr,
        "train_number": str(rng.randint(12000, 12999)),
        "train_name": rng.choice(train_names),
        "from_station": "NDLS",
        "to_station": "BCT",
        "boarding_point": "NDLS",
        "date_of_journey": "2025-05-15",
        "travel_class": rng.choice(["3A", "2A", "SL"]),
        "chart_prepared": rng.choice([True, False]),
        "overall_status": overall_status,
        "confirmation_probability": prob,
        "passengers": passengers,
        "source": "Simulated",
    }

def get_pnr_status(pnr: str) -> Dict[str, Any]:
    """
    Fetches the PNR status. Raises ValueError for invalid PNR.
    """
    if not is_valid_pnr(pnr):
        raise ValueError("Invalid PNR")
    
    return generate_pnr_data(pnr)

