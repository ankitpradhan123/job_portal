from rest_framework import serializers

from app.models import Job

from .company import CompanyShortSerializer

class JobListSerializer(serializers.ModelSerializer):
    company = CompanyShortSerializer(read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'location', 'location_type',
            'employment_type', 'experience_level',
            'salary_min', 'salary_max', 'salary_currency', 'posted_at',
        ]


class JobDetailSerializer(serializers.ModelSerializer):
    company = CompanyShortSerializer(read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'description', 'location', 'location_type',
            'employment_type', 'experience_level',
            'salary_min', 'salary_max', 'salary_currency', 'source_url', 'source_platform',
            'posted_at', 'expires_at', 'created_at', 'updated_at',
        ]


class TitleSuggestionSerializer(serializers.Serializer):
    title = serializers.CharField()
    count = serializers.IntegerField()
