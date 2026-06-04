"""
DEPRECATED: This file is kept for backward compatibility.
All serializers have been moved to the serializers/ package organized by domain.
Import from the new location:
  - from .serializers.user_serializers import UserSerializer, UserProfileSerializer
  - from .serializers.resume_serializers import ResumeSerializer
  - from .serializers.job_serializers import JobDescriptionSerializer
  - from .serializers.analysis_serializers import AnalysisSerializer
"""

# Backward compatibility imports
from .serializers import (
    UserSerializer,
    UserProfileSerializer,
    SkillsDatabaseSerializer,
    ResumeSerializer,
    ResumeUploadSerializer,
    JobDescriptionSerializer,
    JobDescriptionCreateSerializer,
    AnalysisSerializer,
    AnalysisRequestSerializer,
    AnalysisResultSerializer,
)

__all__ = [
    "UserSerializer",
    "UserProfileSerializer",
    "SkillsDatabaseSerializer",
    "ResumeSerializer",
    "ResumeUploadSerializer",
    "JobDescriptionSerializer",
    "JobDescriptionCreateSerializer",
    "AnalysisSerializer",
    "AnalysisRequestSerializer",
    "AnalysisResultSerializer",
]
