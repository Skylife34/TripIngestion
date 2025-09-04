"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
--Consultas solicitadas

  -- Query 1: From the two most commonly appearing regions, which is the latest datasource?

WITH region_counts AS (
    SELECT region, COUNT(*) AS trip_count
    FROM trips
    GROUP BY region
    ORDER BY trip_count DESC
    LIMIT 2
),
latest_datasources AS (
    SELECT region, datasource, timestamp,
           ROW_NUMBER() OVER (PARTITION BY region ORDER BY timestamp DESC) AS rn
    FROM trips
    WHERE region IN (SELECT region FROM region_counts)
)
SELECT region, datasource AS latest_datasource
FROM latest_datasources
WHERE rn = 1;

-- Query 2: What regions has the "cheap_mobile" datasource appeared in?

SELECT DISTINCT region
FROM trips
WHERE datasource = 'cheap_mobile';
