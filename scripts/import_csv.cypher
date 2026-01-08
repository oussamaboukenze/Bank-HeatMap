// Put final.csv in Neo4j import folder.
// Requires APOC for md5. If APOC is missing, replace agency_id generation with your own ID.

LOAD CSV WITH HEADERS FROM 'file:///final.csv' AS row
WITH row
WHERE row.latitude IS NOT NULL AND row.longitude IS NOT NULL

MERGE (c:City {name: toLower(trim(row.City))})

MERGE (a:Agency {agency_id: toString(apoc.util.md5(row.BusinessName + '|' + row.Address))})
SET a.name = row.BusinessName,
    a.address = row.Address,
    a.latitude = toFloat(row.latitude),
    a.longitude = toFloat(row.longitude),
    a.avg_review_score = toFloat(row.avg_review_score),
    a.review_count = toInteger(row.review_count),
    a.avg_stars = toFloat(row.avg_stars),
    a.final_score = toFloat(row.final_score)

MERGE (a)-[:LOCATED_IN]->(c);
