"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from app.database import Base
from app.db import Base

class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    region = Column(String, index=True)
    origin_lat = Column(Float)
    origin_lon = Column(Float)
    destination_lat = Column(Float)
    destination_lon = Column(Float)
    timestamp = Column(DateTime, index=True)
    datasource = Column(String)

    # Índices adicionales para mejorar performance en queries geográficas y temporales
    __table_args__ = (
        Index("ix_trips_origin_coords", origin_lat, origin_lon),
        Index("ix_trips_destination_coords", destination_lat, destination_lon),
    )


class TripGroup(Base):
    __tablename__ = "trip_groups"

    id = Column(Integer, primary_key=True, index=True)
    origin_lat = Column(Float)
    origin_lon = Column(Float)
    destination_lat = Column(Float)
    destination_lon = Column(Float)
    hour_of_day = Column(Integer, index=True)
    trip_count = Column(Integer)
    trip_ref = Column(Integer, ForeignKey("trips.id"))
    group_id = Column(Integer, index=True)


   


