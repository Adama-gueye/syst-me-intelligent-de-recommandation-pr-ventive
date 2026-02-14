from db.cassandra_client import get_cassandra_session

session = get_cassandra_session()

def save_historique(data, stress=None, risk=None):
    """Save driving history into Cassandra if available.

    The function is defensive: if the Cassandra driver or session is
    unavailable, it simply logs the action so the app can continue.
    """
    if session is None:
        print("Cassandra session not available — historique non enregistré.")
        return

    try:
        # Example insert - adapt column names and table to your schema
        session.execute(
            "INSERT INTO historique_conduite (driver_id, data, stress, risk) VALUES (%s, %s, %s, %s)",
            (data.get("driver_id"), str(data), stress, risk)
        )
        print("Historique enregistré dans Cassandra.")
    except Exception as e:
        print(f"Erreur lors de l'enregistrement dans Cassandra: {e}")
