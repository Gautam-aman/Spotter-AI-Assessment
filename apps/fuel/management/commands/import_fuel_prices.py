from __future__ import annotations

import csv
import time
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from requests import Session
from requests.exceptions import RequestException

from apps.fuel.models import FuelStation


class Command(BaseCommand):
    help = 'Import fuel prices CSV into the database'

    def add_arguments(self, parser) -> None:
        parser.add_argument('--path', default=settings.FUEL_CSV_PATH)
        parser.add_argument('--geocode-missing', action='store_true')
        parser.add_argument('--geocode-delay-seconds', type=float, default=settings.GEOCODE_DELAY_SECONDS)

    def handle(self, *args, **options) -> None:
        path = Path(options['path'])
        session = Session()
        geocode_missing = options['geocode_missing']
        geocode_delay_seconds = options['geocode_delay_seconds']
        with path.open(newline='', encoding='utf-8-sig') as csv_file:
            reader = csv.DictReader(csv_file)
            stations = []
            for row in reader:
                latitude, longitude = self._extract_coordinates(row)
                if geocode_missing and latitude is None and longitude is None:
                    latitude, longitude = self._geocode_row(session, row)
                    if latitude is not None and longitude is not None:
                        time.sleep(geocode_delay_seconds)
                stations.append(FuelStation(
                    opis_truckstop_id=row.get('OPIS Truckstop ID', '').strip(),
                    name=row.get('Truckstop Name', '').strip(),
                    address=row.get('Address', '').strip(),
                    city=row.get('City', '').strip(),
                    state=row.get('State', '').strip(),
                    rack_id=row.get('Rack ID', '').strip(),
                    fuel_price=Decimal(str(row.get('Retail Price', '0')).strip() or '0'),
                    latitude=latitude,
                    longitude=longitude,
                ))
        FuelStation.objects.all().delete()
        FuelStation.objects.bulk_create(stations, batch_size=1000)
        self.stdout.write(self.style.SUCCESS(f'Imported {len(stations)} fuel stations'))

    def _extract_coordinates(self, row: dict[str, str]) -> tuple[float | None, float | None]:
        raw_latitude = (row.get('Latitude') or '').strip()
        raw_longitude = (row.get('Longitude') or '').strip()
        if not raw_latitude or not raw_longitude:
            return None, None
        return float(raw_latitude), float(raw_longitude)

    def _geocode_row(self, session: Session, row: dict[str, str]) -> tuple[float | None, float | None]:
        query = ', '.join(
            value for value in [
                row.get('Address', '').strip(),
                row.get('City', '').strip(),
                row.get('State', '').strip(),
                'USA',
            ] if value
        )
        try:
            response = session.get(
                settings.GEOCODING_URL,
                params={'q': query, 'format': 'jsonv2', 'limit': 1, 'countrycodes': 'us'},
                headers={'User-Agent': settings.GEOCODING_USER_AGENT},
                timeout=settings.EXTERNAL_REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except RequestException as exc:
            self.stderr.write(self.style.WARNING(f'Geocoding failed for {query}: {exc}'))
            return None, None
        payload = response.json()
        if not payload:
            self.stderr.write(self.style.WARNING(f'No coordinates found for {query}'))
            return None, None
        return float(payload[0]['lat']), float(payload[0]['lon'])
