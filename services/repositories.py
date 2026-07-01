from __future__ import annotations

from datetime import timedelta
from typing import Iterable

from django.utils import timezone

from apps.fuel.models import FuelStation
from apps.routing.models import RouteCache


class FuelStationRepository:
    def all(self) -> Iterable[FuelStation]:
        return FuelStation.objects.all()


class RouteCacheRepository:
    def get_fresh(self, start: str, destination: str, ttl_seconds: int) -> RouteCache | None:
        cutoff = timezone.now() - timedelta(seconds=ttl_seconds)
        return RouteCache.objects.filter(
            start=start,
            destination=destination,
            cached_at__gte=cutoff,
        ).first()

    def upsert(self, *, start: str, destination: str, distance_miles: float, duration_hours: float, polyline: str, geometry: list[list[float]]) -> RouteCache:
        route, _ = RouteCache.objects.update_or_create(
            start=start,
            destination=destination,
            defaults={
                'distance_miles': distance_miles,
                'duration_hours': duration_hours,
                'polyline': polyline,
                'geometry': geometry,
            },
        )
        return route
