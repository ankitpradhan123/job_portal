from django.db import models

from core.constants import ScraperRunStatus


class ScraperSource(models.Model):
    source_type = models.CharField(max_length=50, unique=True)  # jsearch, naukri, etc.
    config = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = '"app"."scraper_source"'

    def __str__(self):
        return self.source_type


class ScraperRun(models.Model):
    source = models.ForeignKey(ScraperSource, on_delete=models.CASCADE, related_name='runs')
    status = models.CharField(max_length=20, choices=ScraperRunStatus.CHOICES, default=ScraperRunStatus.RUNNING)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    jobs_fetched = models.PositiveIntegerField(default=0)
    jobs_created = models.PositiveIntegerField(default=0)
    jobs_updated = models.PositiveIntegerField(default=0)
    error_log = models.TextField(blank=True)

    class Meta:
        db_table = '"app"."scraper_run"'
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.source.source_type} run @ {self.started_at}'
