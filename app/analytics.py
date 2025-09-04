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
from app.models import Trip
from datetime import datetime
from collections import defaultdict

def average_weekly_trips_by_region(db: Session, region: str) -> float:
    trips = db.query(Trip).filter(Trip.region == region).all()

    if not trips:
        print(f"No se encontraron viajes para la región: {region}")
        return 0.0

    # Agrupamos por semana (año + semana ISO)
    weekly_counts = defaultdict(int)
    for trip in trips:
        year_week = trip.timestamp.isocalendar()[:2]  # (año, semana)
        weekly_counts[year_week] += 1

    average = sum(weekly_counts.values()) / len(weekly_counts)
    print(f"Promedio semanal de viajes en '{region}': {average:.2f}")
    return average


def average_weekly_trips_by_bbox(db: Session, min_lat, min_lon, max_lat, max_lon) -> float:
    trips = db.query(Trip).filter(
        Trip.origin_lat >= min_lat,
        Trip.origin_lat <= max_lat,
        Trip.origin_lon >= min_lon,
        Trip.origin_lon <= max_lon
    ).all()

    if not trips:
        print(f"No se encontraron viajes en el área indicada.")
        return 0.0

    weekly_counts = defaultdict(int)
    for trip in trips:
        year_week = trip.timestamp.isocalendar()[:2]
        weekly_counts[year_week] += 1

    average = sum(weekly_counts.values()) / len(weekly_counts)
    print(f"Promedio semanal de viajes en área (bbox): {average:.2f}")
    return average
