from django.conf import settings
from django.db import models

from core.constants import ApplicationStatus


class SavedJob(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey('app.Job', on_delete=models.CASCADE, related_name='saved_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = '"app"."saved_job"'
        unique_together = [('user', 'job')]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} saved {self.job.title}'


class JobApplication(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey('app.Job', on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=ApplicationStatus.CHOICES, default=ApplicationStatus.INTERESTED)
    applied_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = '"app"."job_application"'
        unique_together = [('user', 'job')]
        ordering = ['-applied_at']

    def __str__(self):
        return f'{self.user.email} → {self.job.title} ({self.status})'
