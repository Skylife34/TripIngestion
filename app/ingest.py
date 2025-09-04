"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
import pandas as pd
from sqlalchemy.orm import Session
from .models import Trip
from .utils import extract_coords
from datetime import datetime

def ingest_csv(filepath: str, db: Session):
    df = pd.read_csv(filepath)
    trip_objects = []

    for _, row in df.iterrows():
        origin_lat, origin_lon = extract_coords(row['origin_coord'])
        destination_lat, destination_lon = extract_coords(row['destination_coord'])
        timestamp = datetime.strptime(row['datetime'], "%Y-%m-%d %H:%M:%S")

        trip = Trip(
            region=row['region'],
            origin_lat=origin_lat,
            origin_lon=origin_lon,
            destination_lat=destination_lat,
            destination_lon=destination_lon,
            timestamp=timestamp,
            datasource=row['datasource']
        )
        trip_objects.append(trip)

    # Ingesta masiva optimizada
    db.bulk_save_objects(trip_objects)
    db.commit()
    print(f"Ingestados {len(trip_objects)} viajes usando bulk_save_objects.")
