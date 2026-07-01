from __future__ import annotations

from django.conf import settings
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from api.serializers import OptimizeRouteRequestSerializer
from services.fuel_service import FuelStationService
from services.optimization_service import OptimizationService
from services.route_service import RouteService


class OptimizeRouteView(APIView):
    def post(self, request):
        serializer = OptimizeRouteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data
        try:
            route = RouteService().get_route(**validated)
            fuel_service = FuelStationService()
            fuel_stops, fuel_summary = OptimizationService(fuel_service=fuel_service).optimize(route)
        except ValueError as exc:
            raise ValidationError({'detail': str(exc)}) from exc
        candidates = fuel_service.candidates_along_route(route.geometry, settings.ROUTE_CORRIDOR_MILES)
        station_lookup = {candidate.station.name: candidate.station for candidate in candidates}

        origin = route.geometry[0]
        destination = route.geometry[-1]
        geojson_features = [
            {
                'type': 'Feature',
                'geometry': {'type': 'LineString', 'coordinates': [[lon, lat] for lat, lon in route.geometry]},
                'properties': {'kind': 'route'},
            },
            {
                'type': 'Feature',
                'geometry': {'type': 'Point', 'coordinates': [origin[1], origin[0]]},
                'properties': {'kind': 'origin', 'label': validated['start']},
            },
            {
                'type': 'Feature',
                'geometry': {'type': 'Point', 'coordinates': [destination[1], destination[0]]},
                'properties': {'kind': 'destination', 'label': validated['destination']},
            },
        ]
        for stop in fuel_stops:
            station = station_lookup.get(stop.station_name)
            if station:
                geometry = {'type': 'Point', 'coordinates': [station.longitude, station.latitude]}
            else:
                geometry = {'type': 'Point', 'coordinates': [0, 0]}
            geojson_features.append({'type': 'Feature', 'geometry': geometry, 'properties': {'kind': 'fuel_stop', **stop.__dict__}})

        return Response({
            'route': {
                'distance_miles': round(route.distance_miles, 2),
                'duration_hours': round(route.duration_hours, 2),
                'polyline': route.polyline,
            },
            'fuel_stops': [stop.__dict__ for stop in fuel_stops],
            'fuel_summary': fuel_summary,
            'geojson': {'type': 'FeatureCollection', 'features': geojson_features},
        }, status=status.HTTP_200_OK)
