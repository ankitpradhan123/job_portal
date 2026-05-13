from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Category, Job, Tag
from app.repositories.company_repo import CompanyRepository
from app.repositories.job_repo import JobRepository
from app.serializers.job import CategorySerializer, TagSerializer


class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    pagination_class = None

    def get_queryset(self):
        return Category.objects.all()


class TagListView(generics.ListAPIView):
    serializer_class = TagSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Tag.objects.all()
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(name__icontains=q)
        return qs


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
