"""
Serializers for Analysis-related models
"""

from rest_framework import serializers
from django.core.exceptions import ValidationError

from ..models import Analysis, Resume, JobDescription
from ..services.resume_service import ResumeService
from ..services.job_service import JobService
from .user_serializers import UserSerializer, UserMiniSerializer
from .resume_serializers import ResumeMiniSerializer
from .job_serializers import JobDescriptionMiniSerializer


class AnalysisSerializer(serializers.ModelSerializer):
    """Full analysis serializer with optimized nested serializers"""
    user = UserSerializer(read_only=True)
    resume = ResumeMiniSerializer(read_only=True)
    job_description = JobDescriptionMiniSerializer(read_only=True)
    
    class Meta:
        model = Analysis
        fields = "__all__"
        extra_kwargs = {
            'id': {'read_only': True},
            'user': {'read_only': True},
            'created_at': {'read_only': True},
            'ats_score': {
                'read_only': True,
                'min_value': 0,
                'max_value': 100
            },
            'skills_score': {
                'read_only': True,
                'min_value': 0,
                'max_value': 100
            }
        }
    
    def validate_skills_matched(self, value):
        """Validate skills matched list"""
        if value:
            return self._validate_skills_list(value)
        return value
    
    def validate_skills_missing(self, value):
        """Validate skills missing list"""
        if value:
            return self._validate_skills_list(value)
        return value
    
    def _validate_skills_list(self, skills):
        """Common validation for skills lists"""
        if not isinstance(skills, list):
            raise serializers.ValidationError("Skills must be a list.")
        
        if len(skills) > 100:
            raise serializers.ValidationError("Maximum 100 skills allowed.")
        
        for skill in skills:
            if not isinstance(skill, str):
                raise serializers.ValidationError("Each skill must be a string.")
            
            if len(skill.strip()) < 1:
                raise serializers.ValidationError("Skill cannot be empty.")
            
            if len(skill) > 50:
                raise serializers.ValidationError("Skill name too long. Maximum 50 characters.")
        
        return skills


class AnalysisRequestSerializer(serializers.Serializer):
    """Serializer for analysis requests with ownership validation"""
    resume_id = serializers.UUIDField()
    job_description_id = serializers.UUIDField()
    
    def validate_resume_id(self, value):
        """Validate resume exists and user has access"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")
        
        try:
            Resume.objects.only('id').get(id=value, user=request.user)
        except Resume.DoesNotExist:
            raise serializers.ValidationError("Resume not found or you don't have permission to access it.")
        
        return value
    
    def validate_job_description_id(self, value):
        """Validate job description exists and user has access"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")
        
        try:
            JobDescription.objects.only('id').get(id=value, user=request.user)
        except JobDescription.DoesNotExist:
            raise serializers.ValidationError("Job description not found or you don't have permission to access it.")
        
        return value


class AnalysisResultSerializer(serializers.Serializer):
    """Serializer for analysis results response with validation"""
    score = serializers.IntegerField(min_value=0, max_value=100)
    skills_matched = serializers.ListField(
        child=serializers.CharField(min_length=1, max_length=50),
        max_length=100
    )
    skills_missing = serializers.ListField(
        child=serializers.CharField(min_length=1, max_length=50),
        max_length=100
    )
    recommendations = serializers.ListField(
        child=serializers.CharField(),
        max_length=50
    )
    processing_time = serializers.FloatField(min_value=0)
    detailed_analysis = serializers.DictField()
