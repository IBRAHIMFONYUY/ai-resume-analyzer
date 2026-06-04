"""
Serializers module - organized by domain
"""

from .user_serializers import (
    UserSerializer,
    UserMiniSerializer,
    UserProfileSerializer,
    SkillsDatabaseSerializer
)
from .resume_serializers import (
    ResumeSerializer,
    ResumeMiniSerializer,
    ResumeUploadSerializer
)
from .job_serializers import (
    JobDescriptionSerializer,
    JobDescriptionMiniSerializer,
    JobDescriptionCreateSerializer
)
from .analysis_serializers import (
    AnalysisSerializer,
    AnalysisRequestSerializer,
    AnalysisResultSerializer
)

__all__ = [
    # User serializers
    'UserSerializer',
    'UserMiniSerializer',
    'UserProfileSerializer',
    'SkillsDatabaseSerializer',
    # Resume serializers
    'ResumeSerializer',
    'ResumeMiniSerializer',
    'ResumeUploadSerializer',
    # Job serializers
    'JobDescriptionSerializer',
    'JobDescriptionMiniSerializer',
    'JobDescriptionCreateSerializer',
    # Analysis serializers
    'AnalysisSerializer',
    'AnalysisRequestSerializer',
    'AnalysisResultSerializer',
]
