
"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
 --Estructura de la DB

 --Create table: trips
CREATE TABLE IF NOT EXISTS trips (
    id SERIAL PRIMARY KEY,
    region VARCHAR,
    origin_lat FLOAT,
    origin_lon FLOAT,
    destination_lat FLOAT,
    destination_lon FLOAT,
    timestamp TIMESTAMP,
    datasource VARCHAR
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_trips_region ON trips(region);
CREATE INDEX IF NOT EXISTS idx_trips_timestamp ON trips(timestamp);
CREATE INDEX IF NOT EXISTS idx_trips_origin_coords ON trips(origin_lat, origin_lon);
CREATE INDEX IF NOT EXISTS idx_trips_destination_coords ON trips(destination_lat, destination_lon);

-- Create table: trip_groups
CREATE TABLE IF NOT EXISTS trip_groups (
    id SERIAL PRIMARY KEY,
    origin_lat FLOAT,
    origin_lon FLOAT,
    destination_lat FLOAT,
    destination_lon FLOAT,
    hour_of_day INT,
    trip_count INT,
    trip_ref INT REFERENCES trips(id),
    group_id INT
);

-- Indexes for performance on grouping
CREATE INDEX IF NOT EXISTS idx_trip_groups_hour ON trip_groups(hour_of_day);
CREATE INDEX IF NOT EXISTS idx_trip_groups_group_id ON trip_groups(group_id);
