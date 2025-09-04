"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
import os
from app.database import Base, engine, SessionLocal
from app.ingest import ingest_csv
#from app.grouping import group_similar_trips
from app.grouping import group_trips
from app import models
from app.analytics import average_weekly_trips_by_region, average_weekly_trips_by_bbox  

def main():
    Base.metadata.create_all(bind=engine)
    csv_path = os.path.join("data", "trips.csv")
    db = SessionLocal()

    try:
        ingest_csv(csv_path, db)
        print("Ingesta completada correctamente.")
        group_trips(db)

        # Calcular promedios semanales
        average_weekly_trips_by_region(db, "Prague")
        average_weekly_trips_by_region(db, "Turin")

        average_weekly_trips_by_bbox(db,
            min_lat=44.99, min_lon=7.67,
            max_lat=45.1,  max_lon=7.75
        )

    except Exception as e:
        print(f" Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
