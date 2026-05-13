from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Company, Job
from app.repositories.company_repo import CompanyRepository
from app.serializers.company import CompanyDetailSerializer, CompanyListSerializer
from app.serializers.job import JobListSerializer


class CompanyListView(generics.ListAPIView):
    serializer_class = CompanyListSerializer

    def get_queryset(self):
        qs = CompanyRepository().get_with_job_count()
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(name__icontains=q)
        return qs


class CompanyDetailView(APIView):
    def get(self, request, company_id):
        try:
            company = CompanyRepository().get_by_id(company_id)
        except Company.DoesNotExist:
            return Response({'error': 'Company not found.'}, status=status.HTTP_404_NOT_FOUND)
        company.job_count = Job.objects.filter(company=company, is_active=True).count()
        return Response(CompanyDetailSerializer(company).data)


class CompanyJobsView(generics.ListAPIView):
    serializer_class = JobListSerializer

    def get_queryset(self):
        return Job.objects.filter(
            company_id=self.kwargs['company_id'], is_active=True
        ).select_related('company', 'category')
