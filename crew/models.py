from django.db import models


class Duty(models.Model):
    title = models.CharField(max_length=60)
    day = models.DateField()
    report = models.TimeField()
    start = models.TimeField()
    end = models.TimeField()
    crew = models.JSONField()
    operation = models.UUIDField(unique=True)
