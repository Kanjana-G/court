from django.db import models

class Case(models.Model):
    case_id = models.CharField(max_length=50)
    court = models.CharField(max_length=100)
    case_type = models.CharField(max_length=100)
    filing_date = models.DateField()
    disposal_date = models.DateField(null=True, blank=True)