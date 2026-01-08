from backend.neo4j_db import Neo4jDB

db = Neo4jDB()

# ---------- CRUD Agencies ----------
def list_agencies(limit=200):
    q = """
    MATCH (a:Agency)-[:LOCATED_IN]->(c:City)
    RETURN a.agency_id AS agency_id, a.name AS name, a.address AS address,
           a.latitude AS latitude, a.longitude AS longitude,
           a.final_score AS final_score, a.avg_stars AS avg_stars,
           a.review_count AS review_count, a.avg_review_score AS avg_review_score,
           c.name AS city
    ORDER BY a.final_score DESC
    LIMIT $limit
    """
    return [r.data() for r in db.run(q, {"limit": limit})]

def create_agency(payload):
    q = """
    MERGE (c:City {name: toLower(trim($city))})
    CREATE (a:Agency {agency_id: $agency_id})
    SET a.name=$name, a.address=$address,
        a.latitude=$latitude, a.longitude=$longitude,
        a.final_score=$final_score, a.avg_stars=$avg_stars,
        a.review_count=$review_count, a.avg_review_score=$avg_review_score
    MERGE (a)-[:LOCATED_IN]->(c)
    RETURN a.agency_id AS agency_id
    """
    res = db.run(q, payload)
    return res[0].data() if res else None

def update_agency(agency_id, payload):
    q = """
    MATCH (a:Agency {agency_id:$agency_id})-[r:LOCATED_IN]->(old:City)
    MERGE (c:City {name: toLower(trim($city))})
    SET a.name=$name, a.address=$address,
        a.latitude=$latitude, a.longitude=$longitude,
        a.final_score=$final_score, a.avg_stars=$avg_stars,
        a.review_count=$review_count, a.avg_review_score=$avg_review_score
    DELETE r
    MERGE (a)-[:LOCATED_IN]->(c)
    RETURN a.agency_id AS agency_id
    """
    params = {"agency_id": agency_id, **payload}
    res = db.run(q, params)
    return res[0].data() if res else None

def delete_agency(agency_id):
    q = """
    MATCH (a:Agency {agency_id:$agency_id})
    DETACH DELETE a
    RETURN $agency_id AS deleted
    """
    res = db.run(q, {"agency_id": agency_id})
    return res[0].data() if res else None

# ---------- Heatmap helpers ----------
def filter_agencies(city=None, min_score=None, max_score=None, limit=5000):
    q = """
    MATCH (a:Agency)-[:LOCATED_IN]->(c:City)
    WHERE ($city IS NULL OR c.name = toLower(trim($city)))
      AND ($min_score IS NULL OR a.final_score >= $min_score)
      AND ($max_score IS NULL OR a.final_score <= $max_score)
    RETURN a.name AS name, a.address AS address,
           a.latitude AS latitude, a.longitude AS longitude,
           a.final_score AS final_score, c.name AS city
    LIMIT $limit
    """
    params = {"city": city, "min_score": min_score, "max_score": max_score, "limit": limit}
    return [r.data() for r in db.run(q, params)]

def list_cities():
    q = "MATCH (c:City) RETURN c.name AS name ORDER BY c.name"
    return [r["name"] for r in db.run(q)]

# ---------- Dashboard ----------
def dashboard_stats():
    # KPIs
    q = """
    MATCH (a:Agency)-[:LOCATED_IN]->(c:City)
    WITH count(a) AS total_agencies,
         avg(a.final_score) AS avg_final_score,
         avg(a.avg_stars) AS avg_stars,
         sum(coalesce(a.review_count,0)) AS total_reviews
    RETURN total_agencies, avg_final_score, avg_stars, total_reviews
    """
    kpi = db.run(q)[0].data()

    # Top cities
    q2 = """
    MATCH (a:Agency)-[:LOCATED_IN]->(c:City)
    RETURN c.name AS city,
           count(a) AS agencies,
           avg(a.final_score) AS avg_final
    ORDER BY avg_final DESC
    LIMIT 10
    """
    top_cities = [x.data() for x in db.run(q2)]

    # Top agencies
    q3 = """
    MATCH (a:Agency)-[:LOCATED_IN]->(c:City)
    RETURN a.name AS name, c.name AS city,
           a.final_score AS final_score, a.review_count AS review_count
    ORDER BY a.final_score DESC, a.review_count DESC
    LIMIT 10
    """
    top_agencies = [x.data() for x in db.run(q3)]

    # Donut counts
    q_counts = """
    MATCH (a:Agency)
    WITH
      sum(CASE WHEN a.final_score < 0.33 THEN 1 ELSE 0 END) AS bad,
      sum(CASE WHEN a.final_score >= 0.33 AND a.final_score < 0.66 THEN 1 ELSE 0 END) AS mid,
      sum(CASE WHEN a.final_score >= 0.66 THEN 1 ELSE 0 END) AS good
    RETURN bad, mid, good
    """
    score_counts = db.run(q_counts)[0].data()

    # dist désactivée pour compatibilité
    dist = {}

    return {
        "kpi": kpi,
        "top_cities": top_cities,
        "top_agencies": top_agencies,
        "dist": dist,
        "score_counts": score_counts,
    }
