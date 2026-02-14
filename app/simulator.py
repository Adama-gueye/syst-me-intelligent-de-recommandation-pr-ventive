import random
import uuid


def simulate_drive():
    """Return a synthetic driving data sample for testing.

    The structure should at least provide a `driver_id` key and a few
    numeric metrics used to compute stress.
    """
    return {
        "driver_id": str(uuid.uuid4()),
        "vitesse_moyenne": random.uniform(30, 130),
        "freinage_brutal": random.randint(0, 20),
        "zone": random.choice(["Urbaine", "Autoroute", "Rurale"]),
        "meteo": random.choice(["Soleil", "Pluie", "Brouillard"]),
    }