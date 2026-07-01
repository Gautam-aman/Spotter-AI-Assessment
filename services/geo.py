from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from typing import Iterable, Sequence

Coordinate = tuple[float, float]
EARTH_RADIUS_MILES = 3958.8


def haversine_miles(first: Coordinate, second: Coordinate) -> float:
    lat1, lon1 = first
    lat2, lon2 = second
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * asin(sqrt(a))


def polyline_encode(coords: Sequence[Coordinate], precision: int = 5) -> str:
    factor = 10**precision
    output: list[str] = []
    prev_lat = 0
    prev_lon = 0
    for lat, lon in coords:
        lat_i = int(round(lat * factor))
        lon_i = int(round(lon * factor))
        for value in (lat_i - prev_lat, lon_i - prev_lon):
            value = ~(value << 1) if value < 0 else value << 1
            while value >= 0x20:
                output.append(chr((0x20 | (value & 0x1F)) + 63))
                value >>= 5
            output.append(chr(value + 63))
        prev_lat = lat_i
        prev_lon = lon_i
    return ''.join(output)


def cumulative_distances(coords: Sequence[Coordinate]) -> list[float]:
    total = 0.0
    distances = [0.0]
    for idx in range(1, len(coords)):
        total += haversine_miles(coords[idx - 1], coords[idx])
        distances.append(total)
    return distances


def min_distance_to_route(point: Coordinate, route: Iterable[Coordinate]) -> float:
    return min(haversine_miles(point, coord) for coord in route)
