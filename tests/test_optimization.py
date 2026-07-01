from decimal import Decimal
from unittest.mock import Mock, patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.fuel.models import FuelStation
from services.optimization_service import OptimizationService
from services.route_service import RouteResult


@override_settings(VEHICLE_MPG=10, VEHICLE_MAX_RANGE_MILES=500, VEHICLE_TANK_CAPACITY_GALLONS=50, ROUTE_CORRIDOR_MILES=10)
class OptimizationTests(TestCase):
    def setUp(self) -> None:
        FuelStation.objects.bulk_create([
            FuelStation(name='A', address='1', city='X', state='TX', fuel_price=Decimal('3.50'), latitude=32.0, longitude=-97.0),
            FuelStation(name='B', address='2', city='Y', state='OK', fuel_price=Decimal('3.10'), latitude=35.0, longitude=-97.0),
            FuelStation(name='C', address='3', city='Z', state='KS', fuel_price=Decimal('3.80'), latitude=38.0, longitude=-97.0),
        ])

    def test_cost_and_stop_selection(self):
        route = RouteResult(
            distance_miles=900,
            duration_hours=13,
            polyline='abc',
            geometry=[(32.0, -97.0), (35.0, -97.0), (38.0, -97.0), (40.0, -97.0)],
        )
        stops, summary = OptimizationService().optimize(route)
        self.assertGreaterEqual(len(stops), 1)
        self.assertEqual(summary['fuel_needed_gallons'], 90.0)
        self.assertGreater(summary['estimated_total_cost'], 0)

    def test_optimize_endpoint(self):
        client = APIClient()
        fake_route = RouteResult(distance_miles=300, duration_hours=5, polyline='abc', geometry=[(32.0, -97.0), (35.0, -97.0)])
        with patch('api.views.RouteService.get_route', return_value=fake_route):
            response = client.post('/api/routes/optimize', {'start': 'Dallas, TX', 'destination': 'Oklahoma City, OK'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('route', response.json())

    def test_import_command_geocodes_missing_coordinates(self):
        response = Mock()
        response.json.return_value = [{'lat': '32.7767', 'lon': '-96.7970'}]
        response.raise_for_status.return_value = None
        csv_content = '\n'.join([
            'OPIS Truckstop ID,Truckstop Name,Address,City,State,Rack ID,Retail Price',
            '7,WOODSHED OF BIG CABIN,I-44, EXIT 283 & US-69,Big Cabin,OK,307,3.00733333',
        ])
        with open('test_import.csv', 'w', encoding='utf-8') as handle:
            handle.write(csv_content)
        with patch('apps.fuel.management.commands.import_fuel_prices.Session.get', return_value=response):
            from django.core.management import call_command
            call_command('import_fuel_prices', path='test_import.csv', geocode_missing=True, geocode_delay_seconds=0)
        station = FuelStation.objects.get()
        self.assertEqual(station.opis_truckstop_id, '7')
        self.assertIsNotNone(station.latitude)
