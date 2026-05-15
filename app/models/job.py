import uuid

from django.db import models

from core.base_models import TimeStampedModel
from core.constants import EmploymentType, ExperienceLevel, LocationType


class Job(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    company = models.ForeignKey('app.Company', on_delete=models.CASCADE, related_name='jobs')
    description = models.TextField()
    location = models.CharField(max_length=255)
    location_type = models.CharField(max_length=20, choices=LocationType.CHOICES, default=LocationType.ONSITE)
    employment_type = models.CharField(max_length=20, choices=EmploymentType.CHOICES, default=EmploymentType.FULL_TIME)
    experience_level = models.CharField(max_length=20, choices=ExperienceLevel.CHOICES, default=ExperienceLevel.MID)
    salary_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_currency = models.CharField(max_length=3, default='INR')
    # skills = models.ManyToManyField('app.Tag', blank=True, related_name='jobs')
    # category = models.ForeignKey(
    #     'app.Category', on_delete=models.SET_NULL, null=True, blank=True, related_name='jobs'
    # )
    source_url = models.URLField()
    source_platform = models.CharField(max_length=50, default='jsearch')
    source_hash = models.CharField(max_length=64, unique=True, null=True, blank=True, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    posted_at = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = '"app"."job"'
        ordering = ['-posted_at']

    def __str__(self):
        return f'{self.title} at {self.company.name}'
