import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

class Neo4jDB:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI")
        self.user = os.getenv("NEO4J_USER")
        self.password = os.getenv("NEO4J_PASSWORD")
        if not self.uri or not self.user or not self.password:
            raise RuntimeError(
                "Neo4j env vars missing. Set NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD in .env"
            )
        self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))

    def close(self):
        self.driver.close()

    def run(self, cypher: str, params: dict | None = None):
        with self.driver.session() as session:
            return list(session.run(cypher, params or {}))
