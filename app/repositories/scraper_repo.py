from django.db.models import Avg, Case, Count, FloatField, IntegerField, Value, When
from django.db.models.functions import Cast

from app.models import ScraperRun, ScraperSource
from core.constants import ScraperRunStatus


class ScraperRunRepository:

    def create_run(self, source, status=ScraperRunStatus.RUNNING):
        return ScraperRun.objects.create(source=source, status=status)

    def mark_complete(self, run, status, jobs_fetched=0, jobs_created=0, jobs_updated=0, error_log=''):
        from django.utils import timezone
        run.status = status
        run.completed_at = timezone.now()
        run.jobs_fetched = jobs_fetched
        run.jobs_created = jobs_created
        run.jobs_updated = jobs_updated
        run.error_log = error_log
        run.save()
        return run

    def get_recent_runs(self, source=None, limit=20):
        qs = ScraperRun.objects.select_related('source')
        if source:
            qs = qs.filter(source=source)
        return qs.order_by('-started_at')[:limit]

    def get_failure_rate(self, source):
        from django.db.models import Q
        agg = ScraperRun.objects.filter(source=source).aggregate(
            total=Count('id'),
            failed=Count('id', filter=Q(status=ScraperRunStatus.FAILED)),
        )
        total = agg['total'] or 0
        if total == 0:
            return 0.0
        return (agg['failed'] or 0) / total
