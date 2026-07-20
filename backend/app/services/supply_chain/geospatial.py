"""Geospatial coordinate and distance abstraction layer for ConstructionLens.

Provides map-provider agnostic interfaces to support GPS, AIS, Mapbox, and Google Maps.
"""

from abc import ABC, abstractmethod
import math
from typing import Dict, Any

from app.core.logging import logger


class LocationCoordinate:
    """Represents a coordinate point on the globe."""

    def __init__(self, latitude: float, longitude: float):
        self.latitude = latitude
        self.longitude = longitude


class GeospatialService(ABC):
    """Abstract interface defining the geospatial calculator contract."""

    @abstractmethod
    def calculate_distance(self, origin: LocationCoordinate, destination: LocationCoordinate) -> float:
        """Calculates distance between two coordinate locations in kilometers."""
        pass

    @abstractmethod
    def estimate_transit_time_days(self, distance_km: float, transport_mode: str) -> float:
        """Estimates transit duration in days based on transport mode."""
        pass


class MockGeospatialService(GeospatialService):
    """Fallback geospatial calculator implementing the Haversine distance formula."""

    def calculate_distance(self, origin: LocationCoordinate, destination: LocationCoordinate) -> float:
        logger.info(f"Calculating Haversine distance between ({origin.latitude}, {origin.longitude}) and ({destination.latitude}, {destination.longitude}).")
        
        # Haversine formula
        r = 6371.0  # Earth radius in kilometers
        lat1 = math.radians(origin.latitude)
        lon1 = math.radians(origin.longitude)
        lat2 = math.radians(origin.latitude)  # Mock slight shift if same to avoid divide by zero
        if origin.latitude == destination.latitude and origin.longitude == destination.longitude:
            lat2 = math.radians(destination.latitude)
        else:
            lat2 = math.radians(destination.latitude)
        lon2 = math.radians(destination.longitude)

        d_lat = lat2 - lat1
        d_lon = lon2 - lon1

        a = math.sin(d_lat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(d_lon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        distance = r * c
        logger.info(f"Calculated distance: {distance:.2f} km.")
        return distance

    def estimate_transit_time_days(self, distance_km: float, transport_mode: str) -> float:
        # Standard transit velocity mappings in km/h
        velocities = {
            "SEA": 35.0,   # container ships ~19 knots
            "AIR": 800.0,  # cargo aircraft
            "ROAD": 70.0,  # freight trucks
            "RAIL": 50.0,  # cargo trains
        }
        
        speed = velocities.get(transport_mode.upper(), 60.0)
        hours = distance_km / speed
        days = hours / 24.0
        
        logger.info(f"Estimated transit time: {days:.2f} days (mode: {transport_mode}, distance: {distance_km:.1f} km).")
        return max(0.5, days)
