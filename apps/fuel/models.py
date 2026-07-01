from django.db import models


class FuelStation(models.Model):
    opis_truckstop_id = models.CharField(max_length=64, blank=True)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=120)
    state = models.CharField(max_length=10)
    rack_id = models.CharField(max_length=64, blank=True)
    fuel_price = models.DecimalField(max_digits=6, decimal_places=3)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['opis_truckstop_id']),
            models.Index(fields=['state', 'city']),
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['fuel_price']),
        ]

    def __str__(self) -> str:
        return f'{self.name} ({self.city}, {self.state})'
