"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
from sqlalchemy.orm import Session
from .models import Trip, TripGroup
from datetime import timedelta

def group_trips(db: Session):
    print("Agrupando viajes...")

    trips = db.query(Trip).order_by(Trip.timestamp).all()

    if not trips:
        print("No hay viajes para agrupar.")
        return

    group_id = 1
    group_start = trips[0].timestamp
    group = []

    for trip in trips:
        if trip.timestamp - group_start <= timedelta(minutes=30):
            group.append(trip)
        else:
            # Guardar el grupo actual
            save_group_to_db(db, group_id, group)
            group_id += 1
            group_start = trip.timestamp
            group = [trip]

    # Guardar el último grupo
    if group:
        save_group_to_db(db, group_id, group)

    print("Agrupamiento terminado.")


def save_group_to_db(db: Session, group_id: int, trips: list):
    for trip in trips:
        trip_group = TripGroup(
            trip_id=trip.id,
            group_id=group_id
        )
        db.add(trip_group)
    db.commit()
from sqlalchemy.orm import Session
from app.models import Trip, TripGroup

def group_trips(db: Session):
    print("🔍 Agrupando viajes...")

    trips = db.query(Trip).all()
    groups = {}
    group_id_counter = 1

    for trip in trips:
        key = (
            round(trip.origin_lat, 3),
            round(trip.origin_lon, 3),
            round(trip.destination_lat, 3),
            round(trip.destination_lon, 3),
            trip.timestamp.hour
        )

        if key not in groups:
            groups[key] = {
                "origin_lat": trip.origin_lat,
                "origin_lon": trip.origin_lon,
                "destination_lat": trip.destination_lat,
                "destination_lon": trip.destination_lon,
                "hour_of_day": trip.timestamp.hour,
                "trip_count": 0,
                "group_id": group_id_counter,
                "trip_refs": []
            }
            group_id_counter += 1

        groups[key]["trip_count"] += 1
        groups[key]["trip_refs"].append(trip.id)

    # Vaciar tabla trip_groups antes de insertar (opcional, si querés reemplazar todo)
    db.query(TripGroup).delete()

    for group in groups.values():
        for trip_id in group["trip_refs"]:
            trip_group = TripGroup(
                origin_lat=group["origin_lat"],
                origin_lon=group["origin_lon"],
                destination_lat=group["destination_lat"],
                destination_lon=group["destination_lon"],
                hour_of_day=group["hour_of_day"],
                trip_count=group["trip_count"],
                trip_ref=trip_id,
                group_id=group["group_id"]
            )
            db.add(trip_group)

    db.commit()
    print(f"Agrupamiento completado. {len(groups)} grupos creados.")
