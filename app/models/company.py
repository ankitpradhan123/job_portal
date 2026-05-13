import uuid

from django.db import models

from core.base_models import TimeStampedModel
from core.constants import CompanySize


class Company(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    domain = models.URLField(blank=True)
    logo_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    industry = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=20, choices=CompanySize.CHOICES, blank=True)
    headquarters = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = '"app"."company"'
        verbose_name_plural = 'companies'
        ordering = ['name']

    def __str__(self):
        return self.name
