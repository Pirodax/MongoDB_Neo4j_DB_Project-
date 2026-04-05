from pymongo import MongoClient
from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()

# ── MongoDB ──────────────────────────────────────────────
def get_mongo_collection():
    client = MongoClient(os.getenv("MONGO_URI"))
    db = client["entertainment"]
    return db["films"]

# ── Neo4j ─────────────────────────────────────────────────
def get_neo4j_driver():
    return GraphDatabase.driver(
        os.getenv("NEO4J_URI", ""),
        auth=(os.getenv("NEO4J_USER", ""), os.getenv("NEO4J_PASSWORD", ""))
    )

# ── Test connexions ───────────────────────────────────────
if __name__ == "__main__":
    # MongoDB
    try:
        col = get_mongo_collection()
        print(f"[V] MongoDB OK — {col.count_documents({})} films")
    except Exception as e:
        print(f"[X] MongoDB ERREUR : {e}")

    # Neo4j
    try:
        driver = get_neo4j_driver()
        with driver.session() as session:
            result = session.run("RETURN 1 AS test")
            result.single()
        print("[V] Neo4j OK")
        driver.close()
    except Exception as e:
        print(f"[X] Neo4j ERREUR : {e}")