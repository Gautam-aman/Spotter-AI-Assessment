from __future__ import annotations

from dataclasses import dataclass

from apps.fuel.models import FuelStation
from services.geo import cumulative_distances, min_distance_to_route, haversine_miles
from services.repositories import FuelStationRepository


@dataclass
class CandidateStation:
    station: FuelStation
    mile_marker: float
    distance_from_route_miles: float


class FuelStationService:
    def __init__(self, repository: FuelStationRepository | None = None) -> None:
        self.repository = repository or FuelStationRepository()

    def candidates_along_route(self, route_geometry: list[tuple[float, float]], corridor_miles: float) -> list[CandidateStation]:
        route_distances = cumulative_distances(route_geometry)
        candidates: list[CandidateStation] = []
        for station in self.repository.all():
            if station.latitude is None or station.longitude is None:
                continue
            point = (station.latitude, station.longitude)
            distance = min_distance_to_route(point, route_geometry)
            if distance > corridor_miles:
                continue
            nearest_index = min(range(len(route_geometry)), key=lambda idx: haversine_miles(point, route_geometry[idx]))
            candidates.append(
                CandidateStation(
                    station=station,
                    mile_marker=route_distances[nearest_index],
                    distance_from_route_miles=distance,
                )
            )
        candidates.sort(key=lambda item: item.mile_marker)
        return candidates
