# Fuel Route Optimization API

Production-ready Django REST API for route retrieval, fuel-stop optimization, and GeoJSON map output.

## Stack
- Django + DRF
- PostgreSQL + Redis
- `drf-spectacular` Swagger docs
- Docker Compose

## Setup
1. Copy `.env.example` to `.env`.
2. Install dependencies: `pip install -r requirements.txt`
3. Run migrations: `python manage.py migrate`
4. Import stations: `python manage.py import_fuel_prices --path '/Users/rigelsmacbook/Downloads/Fuel Prices Assessment.csv' --geocode-missing`
5. Start server: `python manage.py runserver`

## API
- `POST /api/routes/optimize`
- `GET /api/schema/`
- `GET /api/docs/swagger/`
- `GET /api/docs/redoc/`

Example request:
```json
{"start":"Dallas, TX","destination":"Chicago, IL"}
```

## Architecture
- `apps/fuel`: models and CSV import command
- `apps/routing`: route cache model
- `services/route_service.py`: geocoding, routing, cache orchestration
- `services/fuel_service.py`: route-corridor candidate discovery
- `services/optimization_service.py`: greedy stop planning and cost calculation
- `api/views.py`: request/response assembly

## Optimization summary
- Vehicle starts full.
- Search stations within a configurable route corridor.
- At each step, choose the cheapest reachable station before range exhaustion.
- Buy enough fuel to refill tank and continue.

## Sample response
```json
{
  "route": {"distance_miles": 925.0, "duration_hours": 14.3, "polyline": "..."},
  "fuel_stops": [],
  "fuel_summary": {"fuel_needed_gallons": 92.5, "estimated_total_cost": 312.45},
  "geojson": {"type": "FeatureCollection", "features": []}
}
```

## Notes
- OSRM is implemented as the default free routing provider.
- Redis caching is supported through `django-redis`.
- The provided CSV does not include coordinates, so the importer supports `--geocode-missing`.
- For production, set `DJANGO_DEBUG=False`, use PostgreSQL + Redis, and configure trusted hosts/origins.
