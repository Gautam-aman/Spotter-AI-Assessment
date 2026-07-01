from rest_framework import serializers


class OptimizeRouteRequestSerializer(serializers.Serializer):
    start = serializers.CharField(max_length=255)
    destination = serializers.CharField(max_length=255)
