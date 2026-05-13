from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Job, JobApplication, SavedJob
from app.serializers.activity import JobApplicationSerializer, SavedJobSerializer
from app.serializers.job import JobDetailSerializer, JobListSerializer, TitleSuggestionSerializer
from app.services.job_search import JobSearchService


def _filters_from_request(request):
    keys = [
        'location', 'location_type', 'employment_type', 'experience_level',
        'category', 'salary_min', 'salary_max', 'skills', 'remote',
        'posted_within', 'sort',
    ]
    return {k: request.query_params.get(k) for k in keys if request.query_params.get(k)}


class JobListView(generics.ListAPIView):
    serializer_class = JobListSerializer

    def get_queryset(self):
        return JobSearchService().search(query=None, filters=_filters_from_request(self.request))


class JobSearchView(generics.ListAPIView):
    serializer_class = JobListSerializer

    def get_queryset(self):
        q = self.request.query_params.get('q', '').strip() or None
        return JobSearchService().search(query=q, filters=_filters_from_request(self.request))


class JobDetailView(APIView):
    def get(self, request, job_id):
        try:
            job = JobSearchService().get_detail(job_id)
        except Job.DoesNotExist:
            return Response({'error': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(JobDetailSerializer(job).data)


class JobTrendingView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 20))
        jobs = JobSearchService().get_trending(limit=limit)
        return Response(JobListSerializer(jobs, many=True).data)


class JobSuggestView(APIView):
    """Autocomplete suggestions for the search bar (typeahead)."""

    def get(self, request):
        q = request.query_params.get('q', '').strip()
        limit = int(request.query_params.get('limit', 10))
        suggestions = JobSearchService().suggest(q, limit=limit)
        return Response(TitleSuggestionSerializer(suggestions, many=True).data)


class SaveJobView(APIView):
    def post(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id, is_active=True)
        except Job.DoesNotExist:
            return Response({'error': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)
        saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
        return Response(
            SavedJobSerializer(saved).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, job_id):
        deleted, _ = SavedJob.objects.filter(user=request.user, job_id=job_id).delete()
        if not deleted:
            return Response({'error': 'Bookmark not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SavedJobsListView(generics.ListAPIView):
    serializer_class = SavedJobSerializer

    def get_queryset(self):
        return SavedJob.objects.filter(user=self.request.user).select_related('job__company')


class JobApplicationView(APIView):
    def post(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id, is_active=True)
        except Job.DoesNotExist:
            return Response({'error': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)
        application, created = JobApplication.objects.get_or_create(
            user=request.user, job=job,
            defaults={
                'status': request.data.get('status', 'interested'),
                'notes': request.data.get('notes', ''),
            },
        )
        return Response(
            JobApplicationSerializer(application).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def patch(self, request, job_id):
        try:
            application = JobApplication.objects.get(user=request.user, job_id=job_id)
        except JobApplication.DoesNotExist:
            return Response({'error': 'Application not found.'}, status=status.HTTP_404_NOT_FOUND)
        for field in ['status', 'notes']:
            if field in request.data:
                setattr(application, field, request.data[field])
        application.save()
        return Response(JobApplicationSerializer(application).data)


class JobApplicationsListView(generics.ListAPIView):
    serializer_class = JobApplicationSerializer

    def get_queryset(self):
        return JobApplication.objects.filter(user=self.request.user).select_related('job__company')
