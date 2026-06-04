"""
Serializers for Resume-related models
"""

from rest_framework import serializers
from django.core.exceptions import ValidationError

from ..models import Resume
from ..services.resume_service import ResumeService
from .user_serializers import UserSerializer, UserMiniSerializer


class ResumeMiniSerializer(serializers.ModelSerializer):
    """Lightweight resume serializer for nested relationships"""
    class Meta:
        model = Resume
        fields = ['id', 'name']


class ResumeSerializer(serializers.ModelSerializer):
    """Full resume serializer with validation"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Resume
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True},
            'user': {'read_only': True},
            'skills_extracted': {'read_only': True},
            'experience_extracted': {'read_only': True},
            'education_extracted': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True}
        }
    
    def validate_text_content(self, value):
        """Validate resume text content"""
        if value:
            service = ResumeService()
            try:
                service.validate_resume_text(value)
            except ValidationError as e:
                raise serializers.ValidationError(str(e))
        return value
    
    def validate_file(self, value):
        """Validate uploaded file"""
        if value:
            service = ResumeService()
            try:
                service.validate_resume_file(value)
            except ValidationError as e:
                raise serializers.ValidationError(str(e))
        return value
    
    def create(self, validated_data):
        """Handle resume creation with file processing"""
        file = validated_data.get('file')
        text_content = validated_data.get('text_content', '')
        
        # If file is provided, extract text using service layer
        if file:
            service = ResumeService()
            try:
                extracted_text = service.process_resume_file(file)
                validated_data['text_content'] = extracted_text
            except ValidationError as e:
                raise serializers.ValidationError(str(e))
        
        return super().create(validated_data)

    


class ResumeUploadSerializer(serializers.ModelSerializer):
    """Serializer for resume upload with file processing"""
    class Meta:
        model = Resume
        fields = ['name', 'file', 'text_content']
    
    def validate(self, data):
        if not data.get("file") and not data.get("text_content"):
            raise serializers.ValidationError(
                "Provide either file or text_content"
            )
        return data
        
    def validate_text_content(self, value):
        """Validate resume text content"""
        if value:
            service = ResumeService()
            try:
                service.validate_resume_text(value)
            except ValidationError as e:
                raise serializers.ValidationError(str(e))
        return value
