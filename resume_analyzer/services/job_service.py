"""
Service layer for Job Description business logic
Handles job description validation and operations
"""

import logging
from typing import Optional
from django.core.exceptions import ValidationError

from ..models import JobDescription

logger = logging.getLogger(__name__)


class JobService:
    """Service class for job description-related business logic"""

    def validate_job_description(self, description: str) -> None:
        """
        Validate job description text

        Args:
            description: Job description text

        Raises:
            ValidationError: If validation fails
        """
        if not description or not description.strip():
            raise ValidationError("Job description cannot be empty.")

        if len(description.strip()) < 50:
            raise ValidationError(
                "Job description too short. Please provide more details."
            )

        if len(description) > 50000:
            raise ValidationError(
                "Job description too large. Maximum 50,000 characters allowed."
            )

    def validate_skills_list(self, skills: list) -> None:
        """
        Validate skills required list

        Args:
            skills: List of skills

        Raises:
            ValidationError: If validation fails
        """
        if not isinstance(skills, list):
            raise ValidationError("Skills must be a list.")

        if len(skills) > 100:
            raise ValidationError("Maximum 100 skills allowed.")

        for skill in skills:
            if not isinstance(skill, str):
                raise ValidationError("Each skill must be a string.")

            if len(skill.strip()) < 1:
                raise ValidationError("Skill cannot be empty.")

            if len(skill) > 50:
                raise ValidationError("Skill name too long. Maximum 50 characters.")

    def get_job_with_ownership(self, job_id: str, user) -> JobDescription:
        """
        Get job description with ownership validation

        Args:
            job_id: Job description UUID
            user: User instance

        Returns:
            JobDescription instance

        Raises:
            JobDescription.DoesNotExist: If job not found or not owned by user
        """
        try:
            return JobDescription.objects.only(
                "id", "user", "title", "description"
            ).get(id=job_id, user=user)
        except JobDescription.DoesNotExist:
            raise JobDescription.DoesNotExist(
                "Job description not found or you don't have permission to access it."
            )
