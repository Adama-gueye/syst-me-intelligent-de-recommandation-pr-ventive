from db.neo4j_client import get_neo4j_driver

driver = get_neo4j_driver()

def update_graph(driver_id, behavior, emotion, risk, recommendation):
    """Update the Neo4j graph if a driver is available; otherwise log."""
    if driver is None:
        print("Neo4j driver not available — graph non mis à jour.")
        return

    try:
        with driver.session() as session:
            session.run(
                """
                MERGE (d:Driver {id: $driver_id})
                MERGE (b:Behavior {type: $behavior})
                MERGE (e:Emotion {level: $emotion})
                MERGE (r:Risk {level: $risk})
                MERGE (rec:Recommendation {message: $rec})

                MERGE (d)-[:HAS_BEHAVIOR]->(b)
                MERGE (b)-[:CAUSES]->(e)
                MERGE (e)-[:INCREASES]->(r)
                MERGE (r)-[:TRIGGERS]->(rec)
                """,
                {
                    "driver_id": driver_id,
                    "behavior": behavior,
                    "emotion": emotion,
                    "risk": risk,
                    "rec": recommendation,
                },
            )
            print("Graph Neo4j mis à jour.")
    except Exception as e:
        print(f"Erreur lors de la mise à jour du graph Neo4j: {e}")
