from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Job
from app.repositories.company_repo import CompanyRepository
from app.repositories.job_repo import JobRepository


class LocationListView(APIView):
    """Distinct, non-empty city values across active jobs."""

    def get(self, request):
        locations = (
            Job.objects.filter(is_active=True)
            .exclude(location='')
            .values_list('location', flat=True)
            .distinct()
            .order_by('location')
        )
        return Response(list(locations))


class PlatformStatsView(APIView):
    def get(self, request):
        return Response({
            'total_jobs': JobRepository().total_active(),
            'total_companies': CompanyRepository().total(),
            'sources': list(JobRepository().count_by_source()),
        })
