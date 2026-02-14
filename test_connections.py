# test_connections.py
from db.redis_client import get_redis_client
from db.neo4j_client import get_neo4j_driver
from db.cassandra_client import get_cassandra_session

def test_redis():
    try:
        r = get_redis_client()
        if r and r.ping():
            print("✅ Redis : connexion OK")
        else:
            print("❌ Redis : pas de connexion")
    except Exception as e:
        print("❌ Redis : erreur ->", e)

def test_neo4j():
    try:
        driver = get_neo4j_driver()
        with driver.session() as session:
            result = session.run("RETURN 1 AS test").single()
            if result and result["test"] == 1:
                print("✅ Neo4j : connexion OK")
            else:
                print("❌ Neo4j : pas de connexion")
    except Exception as e:
        print("❌ Neo4j : erreur ->", e)

def test_cassandra():
    try:
        session = get_cassandra_session()
        row = session.execute("SELECT release_version FROM system.local").one()
        if row:
            print(f"✅ Cassandra : connexion OK (version {row.release_version})")
        else:
            print("❌ Cassandra : pas de connexion")
    except Exception as e:
        print("❌ Cassandra : erreur ->", e)

if __name__ == "__main__":
    test_redis()
    test_neo4j()
    test_cassandra()
