from django.db import models


class RouteCache(models.Model):
    start = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    distance_miles = models.FloatField()
    duration_hours = models.FloatField()
    polyline = models.TextField()
    geometry = models.JSONField(default=list)
    cached_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('start', 'destination')
        indexes = [models.Index(fields=['start', 'destination'])]

    def __str__(self) -> str:
        return f'{self.start} -> {self.destination}'
