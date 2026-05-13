import datetime

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db.models import Count, Q
from django.utils import timezone

from app.models import Job


class JobRepository:

    def search(self, query=None, filters=None):
        qs = Job.objects.filter(is_active=True).select_related('company', 'category').prefetch_related('skills')
        filters = filters or {}

        if query:
            search_query = SearchQuery(query)
            search_vector = SearchVector('title', weight='A') + SearchVector('description', weight='B')
            qs = (
                qs.annotate(search=search_vector, rank=SearchRank(search_vector, search_query))
                .filter(search=search_query)
                .order_by('-rank')
            )

        if filters.get('location'):
            qs = qs.filter(location__icontains=filters['location'])
        if filters.get('location_type'):
            qs = qs.filter(location_type=filters['location_type'])
        if filters.get('employment_type'):
            qs = qs.filter(employment_type=filters['employment_type'])
        if filters.get('experience_level'):
            qs = qs.filter(experience_level=filters['experience_level'])
        if filters.get('category'):
            qs = qs.filter(category__slug=filters['category'])
        if filters.get('salary_min'):
            qs = qs.filter(salary_min__gte=filters['salary_min'])
        if filters.get('salary_max'):
            qs = qs.filter(salary_max__lte=filters['salary_max'])
        if filters.get('skills'):
            skill_slugs = filters['skills'] if isinstance(filters['skills'], list) else filters['skills'].split(',')
            qs = qs.filter(skills__slug__in=skill_slugs).distinct()
        if filters.get('remote'):
            qs = qs.filter(location_type='remote')
        if filters.get('posted_within'):
            cutoff = timezone.now() - datetime.timedelta(days=int(filters['posted_within']))
            qs = qs.filter(posted_at__gte=cutoff)

        if not query:
            sort = filters.get('sort', 'date')
            if sort == 'salary':
                qs = qs.order_by('-salary_max')
            else:
                qs = qs.order_by('-posted_at')

        return qs

    def get_by_id(self, job_id):
        return Job.objects.select_related('company', 'category').prefetch_related('skills').get(
            id=job_id, is_active=True
        )

    def get_recent(self, limit=20):
        return Job.objects.filter(is_active=True).select_related('company').order_by('-posted_at')[:limit]

    def get_by_source_hash(self, hash_val):
        return Job.objects.filter(source_hash=hash_val).first()

    def bulk_create_or_update(self, jobs_data):
        created = updated = 0
        for data in jobs_data:
            source_hash = data.get('source_hash')
            if source_hash:
                existing = Job.objects.filter(source_hash=source_hash).first()
                if existing:
                    for key, val in data.items():
                        setattr(existing, key, val)
                    existing.save()
                    updated += 1
                    continue
            Job.objects.create(**data)
            created += 1
        return created, updated

    def count_by_source(self):
        return list(Job.objects.values('source_platform').annotate(count=Count('id')))

    def total_active(self):
        return Job.objects.filter(is_active=True).count()

    def suggest_titles(self, q, limit=10):
        qs = (
            Job.objects.filter(is_active=True, title__icontains=q)
            .values('title')
            .annotate(count=Count('id'))
            .order_by('title')[:limit]
        )
        return [{'title': item['title'], 'count': item['count']} for item in qs]
