from rest_framework import serializers

from app.models import Company


class CompanyShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'name', 'logo_url', 'domain']


class CompanyListSerializer(serializers.ModelSerializer):
    job_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Company
        fields = ['id', 'name', 'domain', 'logo_url', 'industry', 'size', 'headquarters', 'job_count']


class CompanyDetailSerializer(serializers.ModelSerializer):
    job_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Company
        fields = [
            'id', 'name', 'domain', 'logo_url', 'description',
            'industry', 'size', 'headquarters', 'job_count',
            'created_at', 'updated_at',
        ]
