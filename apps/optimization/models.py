from django.db import models


class OptimizationRun(models.Model):
    start = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    total_distance_miles = models.FloatField()
    estimated_total_cost = models.FloatField()
