from rest_framework import serializers

from app.models import Category, Job, Tag

from .company import CompanyShortSerializer


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']


class JobListSerializer(serializers.ModelSerializer):
    company = CompanyShortSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'location', 'location_type',
            'employment_type', 'experience_level',
            'salary_min', 'salary_max', 'salary_currency',
            'category', 'source_platform', 'posted_at',
        ]


class JobDetailSerializer(serializers.ModelSerializer):
    company = CompanyShortSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    skills = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'description', 'location', 'location_type',
            'employment_type', 'experience_level',
            'salary_min', 'salary_max', 'salary_currency',
            'skills', 'category', 'source_url', 'source_platform',
            'posted_at', 'expires_at', 'created_at', 'updated_at',
        ]


class TitleSuggestionSerializer(serializers.Serializer):
    title = serializers.CharField()
    count = serializers.IntegerField()
