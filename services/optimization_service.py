from __future__ import annotations

from dataclasses import dataclass
from django.conf import settings

from services.fuel_service import CandidateStation, FuelStationService
from services.route_service import RouteResult


@dataclass
class FuelStopPlan:
    station_name: str
    city: str
    state: str
    fuel_price: float
    distance_from_route_miles: float
    mile_marker: float
    gallons_purchased: float


class OptimizationService:
    def __init__(self, fuel_service: FuelStationService | None = None) -> None:
        self.fuel_service = fuel_service or FuelStationService()

    def optimize(self, route: RouteResult) -> tuple[list[FuelStopPlan], dict]:
        candidates = self.fuel_service.candidates_along_route(route.geometry, settings.ROUTE_CORRIDOR_MILES)
        stops = self._build_plan(route.distance_miles, candidates)
        total_gallons = route.distance_miles / settings.VEHICLE_MPG
        total_cost = round(sum(stop.gallons_purchased * stop.fuel_price for stop in stops), 2)
        return stops, {
            'fuel_needed_gallons': round(total_gallons, 2),
            'estimated_total_cost': total_cost,
        }

    def _build_plan(self, total_distance: float, candidates: list[CandidateStation]) -> list[FuelStopPlan]:
        max_range = settings.VEHICLE_MAX_RANGE_MILES
        mpg = settings.VEHICLE_MPG
        tank = settings.VEHICLE_TANK_CAPACITY_GALLONS
        current_reach = max_range
        current_position = 0.0
        current_gallons = tank
        stops: list[FuelStopPlan] = []
        while current_reach < total_distance:
            reachable = [candidate for candidate in candidates if current_position < candidate.mile_marker <= current_reach]
            if not reachable:
                raise ValueError('No reachable fuel stations found along route')
            cheapest = min(reachable, key=lambda item: (float(item.station.fuel_price), item.mile_marker))
            gallons_left = max(current_gallons - ((cheapest.mile_marker - current_position) / mpg), 0)
            gallons_needed = tank - gallons_left
            current_position = cheapest.mile_marker
            current_gallons = tank
            current_reach = current_position + max_range
            stops.append(FuelStopPlan(
                station_name=cheapest.station.name,
                city=cheapest.station.city,
                state=cheapest.station.state,
                fuel_price=float(cheapest.station.fuel_price),
                distance_from_route_miles=round(cheapest.distance_from_route_miles, 2),
                mile_marker=round(cheapest.mile_marker, 2),
                gallons_purchased=round(gallons_needed, 2),
            ))
        return stops
