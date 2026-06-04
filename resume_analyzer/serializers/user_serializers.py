"""
Serializers for User-related models
"""

from rest_framework import serializers
from django.contrib.auth.models import User

from ..models import UserProfile, SkillsDatabase


class UserSerializer(serializers.ModelSerializer):
    """Lightweight user serializer"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class UserMiniSerializer(serializers.ModelSerializer):
    """Minimal user serializer for nested relationships"""
    class Meta:
        model = User
        fields = ['id', 'username']


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = [
            'user', 'target_role', 'target_industry', 'experience_years',
            'key_skills', 'resume_summary', 'career_goals', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'user': {'read_only': True}
        }


class SkillsDatabaseSerializer(serializers.ModelSerializer):
    """Serializer for skills database"""
    class Meta:
        model = SkillsDatabase
        fields = ['id', 'name', 'category', 'synonyms', 'importance_weight', 'created_at']
