"""
Serializers for Job Description-related models
"""

from rest_framework import serializers
from django.core.exceptions import ValidationError

from ..models import JobDescription
from ..services.job_service import JobService
from .user_serializers import UserSerializer, UserMiniSerializer


class JobDescriptionMiniSerializer(serializers.ModelSerializer):
    """Lightweight job description serializer for nested relationships"""
    class Meta:
        model = JobDescription
        fields = ['id', 'title', 'company']


class JobDescriptionSerializer(serializers.ModelSerializer):
    """Full job description serializer with validation"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = JobDescription
        fields = [
            'id', 'user', 'title', 'company', 'category', 'experience_level',
            'description', 'skills_required', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'id': {'read_only': True},
            'user': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True}
        }
    
    def validate_description(self, value):
        """Validate job description text"""
        service = JobService()
        try:
            service.validate_job_description(value)
        except ValidationError as e:
            raise serializers.ValidationError(str(e))
        return value
    
    def validate_skills_required(self, value):
        """Validate skills list"""
        if value:
            service = JobService()
            try:
                service.validate_skills_list(value)
            except ValidationError as e:
                raise serializers.ValidationError(str(e))
        return value


class JobDescriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating job descriptions"""
    class Meta:
        model = JobDescription
        fields = ['title', 'company', 'category', 'experience_level', 'description']
    
    def validate_description(self, value):
        """Validate job description text"""
        service = JobService()
        try:
            service.validate_job_description(value)
        except ValidationError as e:
            raise serializers.ValidationError(str(e))
        return value
