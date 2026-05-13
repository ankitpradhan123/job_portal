from rest_framework import serializers

from app.models import JobApplication, SavedJob

from .job import JobListSerializer


class SavedJobSerializer(serializers.ModelSerializer):
    job = JobListSerializer(read_only=True)

    class Meta:
        model = SavedJob
        fields = ['id', 'job', 'created_at']


class JobApplicationSerializer(serializers.ModelSerializer):
    job = JobListSerializer(read_only=True)

    class Meta:
        model = JobApplication
        fields = ['id', 'job', 'status', 'applied_at', 'notes']
        read_only_fields = ['applied_at']
