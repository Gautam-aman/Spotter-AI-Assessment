from __future__ import annotations

import requests
from dataclasses import dataclass
from django.conf import settings
from django.core.cache import cache

from services.geo import polyline_encode
from services.repositories import RouteCacheRepository


@dataclass
class RouteResult:
    distance_miles: float
    duration_hours: float
    polyline: str
    geometry: list[tuple[float, float]]


class RouteService:
    def __init__(self, repository: RouteCacheRepository | None = None) -> None:
        self.repository = repository or RouteCacheRepository()

    def get_route(self, start: str, destination: str) -> RouteResult:
        cache_key = f'route:{start}:{destination}'
        cached = cache.get(cache_key)
        if cached:
            return RouteResult(**cached)

        stored = self.repository.get_fresh(start, destination, settings.ROUTE_CACHE_TTL_SECONDS)
        if stored:
            result = RouteResult(
                distance_miles=stored.distance_miles,
                duration_hours=stored.duration_hours,
                polyline=stored.polyline,
                geometry=[tuple(coord) for coord in stored.geometry],
            )
            cache.set(cache_key, result.__dict__, settings.ROUTE_CACHE_TTL_SECONDS)
            return result

        result = self._fetch_osrm_route(start, destination)
        self.repository.upsert(
            start=start,
            destination=destination,
            distance_miles=result.distance_miles,
            duration_hours=result.duration_hours,
            polyline=result.polyline,
            geometry=[[lat, lon] for lat, lon in result.geometry],
        )
        cache.set(cache_key, result.__dict__, settings.ROUTE_CACHE_TTL_SECONDS)
        return result

    def _geocode(self, place: str) -> tuple[float, float]:
        response = requests.get(
            settings.GEOCODING_URL,
            params={'q': place, 'format': 'jsonv2', 'limit': 1, 'countrycodes': 'us'},
            headers={'User-Agent': settings.GEOCODING_USER_AGENT},
            timeout=settings.EXTERNAL_REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
        if not payload:
            raise ValueError(f'Unable to geocode {place}')
        return float(payload[0]['lat']), float(payload[0]['lon'])

    def _fetch_osrm_route(self, start: str, destination: str) -> RouteResult:
        start_lat, start_lon = self._geocode(start)
        end_lat, end_lon = self._geocode(destination)
        response = requests.get(
            f'https://router.project-osrm.org/route/v1/driving/{start_lon},{start_lat};{end_lon},{end_lat}',
            params={'overview': 'full', 'geometries': 'geojson'},
            timeout=settings.EXTERNAL_REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        route = response.json()['routes'][0]
        geometry = [(lat, lon) for lon, lat in route['geometry']['coordinates']]
        return RouteResult(
            distance_miles=route['distance'] / 1609.344,
            duration_hours=route['duration'] / 3600,
            polyline=polyline_encode(geometry),
            geometry=geometry,
        )
