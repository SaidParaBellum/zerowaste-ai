from django.db import models
class Product(models.Model):
 name=models.CharField(max_length=120)
 stock=models.PositiveIntegerField()
 days=models.PositiveIntegerField()
 weight=models.FloatField()
 cost=models.FloatField()
 history=models.JSONField(default=list)
