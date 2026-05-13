# import django,os
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
# django.setup()

import logging

from celery import shared_task
from django.utils import timezone
from django.utils.dateparse import parse_datetime

logger = logging.getLogger(__name__)


# @shared_task(name='app.ingest_jobs')
def ingest_jobs():
    """Ingest jobs for all active ScraperSource rows.

    Adding a new scraper = add a strategy + register in ScraperFactory
    + insert a ScraperSource row. This task never needs to change.

    ScraperSource.config shape:
        {
            "queries": ["Python Developer", "Backend Engineer"],
            "country": "India"
        }
    """
    from app.factories.scraper_factory import ScraperFactory
    from app.models import Job, ScraperSource
    from app.repositories.company_repo import CompanyRepository
    from app.repositories.scraper_repo import ScraperRunRepository
    from app.signals.handlers import jobs_ingested
    from core.constants import ScraperRunStatus

    sources = ScraperSource.objects.filter(is_active=True)
    if not sources.exists():
        logger.warning('No active scraper sources found — nothing to ingest.')
        return {'status': 'no_sources'}

    company_repo = CompanyRepository()
    run_repo = ScraperRunRepository()

    for source in sources:
        run = run_repo.create_run(source)
        total_fetched = total_created = total_skipped = 0

        try:
            strategy = ScraperFactory.create(source.source_type)
            queries = source.config.get('queries', ['Software Engineer'])
            country = source.config.get('country', 'India')

            for query in queries:
                try:
                    raw = strategy.fetch(f'{query} in {country}')
                except Exception as exc:
                    logger.error('Fetch failed [source=%s query="%s"]: %s', source.source_type, query, exc)
                    continue

                items = strategy.normalise(raw)
                total_fetched += len(raw)

                for item in items:
                    company_name = item.pop('company_name', '') or 'Unknown'
                    posted_at_raw = item.pop('posted_at', None)
                    item['posted_at'] = parse_datetime(posted_at_raw) if posted_at_raw else timezone.now()

                    source_hash = item.get('source_hash')
                    if source_hash and Job.objects.filter(source_hash=source_hash).exists():
                        total_skipped += 1
                        continue

                    try:
                        company, _ = company_repo.get_or_create_by_name(company_name)
                        Job.objects.create(company=company, **item)
                        total_created += 1
                    except Exception as exc:
                        logger.warning('Failed to save job "%s": %s', item.get('title'), exc)

                logger.info('[%s] query="%s/%s" fetched=%d', source.source_type, query, country, len(raw))

            run_repo.mark_complete(
                run,
                status=ScraperRunStatus.SUCCESS,
                jobs_fetched=total_fetched,
                jobs_created=total_created,
            )
            jobs_ingested.send(sender=ingest_jobs, run=run)

        except Exception as exc:
            logger.error('Ingestion failed for source "%s": %s', source.source_type, exc)
            run_repo.mark_complete(run, status=ScraperRunStatus.FAILED, error_log=str(exc))

    return {'created': total_created, 'skipped': total_skipped}


# if __name__ == "__main__":
#     ingest_jobs()