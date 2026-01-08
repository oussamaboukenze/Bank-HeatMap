// Constraints / Indexes
CREATE CONSTRAINT agency_id_unique IF NOT EXISTS
FOR (a:Agency) REQUIRE a.agency_id IS UNIQUE;

CREATE INDEX city_name_idx IF NOT EXISTS
FOR (c:City) ON (c.name);
