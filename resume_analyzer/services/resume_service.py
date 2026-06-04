"""
Service layer for Resume business logic
Handles file processing, text extraction, and resume-related operations
"""

import logging
from typing import Optional, Dict, Any
from django.core.exceptions import ValidationError

from ..file_processor import FileProcessor, TextCleaner
from ..models import Resume

logger = logging.getLogger(__name__)


class ResumeService:
    """Service class for resume-related business logic"""
    
    def __init__(self):
        self.file_processor = FileProcessor()
        self.text_cleaner = TextCleaner()
    
    def process_resume_file(self, file) -> str:
        """
        Extract and clean text from uploaded resume file
        
        Args:
            file: Django UploadedFile object
            
        Returns:
            Cleaned text content
            
        Raises:
            ValidationError: If file processing fails
        """
        try:
            # Extract text from file
            raw_text = self.file_processor.extract_text(file)
            
            # Clean the text
            cleaned_text = self.text_cleaner.clean_text(raw_text)
            
            # Validate minimum content
            if len(cleaned_text.strip()) < 50:
                raise ValidationError(
                    "Resume content too short. Please provide a resume with more content."
                )
            
            # Validate maximum content
            if len(cleaned_text) > 100000:
                raise ValidationError(
                    "Resume content too large. Maximum 100,000 characters allowed."
                )
            
            return cleaned_text
            
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Failed to process resume file: {str(e)}")
            raise ValidationError("Failed to extract text from file. Please ensure the file is valid.")
    
    def validate_resume_text(self, text_content: str) -> None:
        """
        Validate resume text content
        
        Args:
            text_content: Resume text content
            
        Raises:
            ValidationError: If validation fails
        """
        if not text_content or not text_content.strip():
            raise ValidationError("Resume content cannot be empty.")
        
        if len(text_content.strip()) < 50:
            raise ValidationError(
                "Resume content too short. Please provide a resume with more content."
            )
        
        if len(text_content) > 100000:
            raise ValidationError(
                "Resume content too large. Maximum 100,000 characters allowed."
            )
    
    def validate_resume_file(self, file) -> None:
        """
        Validate uploaded resume file
        
        Args:
            file: Django UploadedFile object
            
        Raises:
            ValidationError: If validation fails
        """
        if not file:
            raise ValidationError("No file provided.")
        
        # Check file size (10MB limit)
        if file.size > 10 * 1024 * 1024:
            raise ValidationError("File size exceeds 10MB limit.")
        
        # Check MIME type
        allowed_types = [
            'application/pdf',
            'text/plain',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/msword'
        ]
        
        if file.content_type not in allowed_types:
            raise ValidationError(
                f"Unsupported file type: {file.content_type}. "
                "Allowed types: PDF, DOCX, TXT"
            )
        
        # Validate file using file processor
        if not self.file_processor.validate_file(file):
            raise ValidationError("Invalid file format or corrupted file.")
    
    def extract_contact_info(self, resume: Resume) -> Dict[str, Optional[str]]:
        """
        Extract contact information from resume
        
        Args:
            resume: Resume instance
            
        Returns:
            Dictionary with contact information
        """
        return self.text_cleaner.extract_contact_info(resume.text_content)
    
    def get_resume_with_ownership(self, resume_id: str, user) -> Resume:
        """
        Get resume with ownership validation
        
        Args:
            resume_id: Resume UUID
            user: User instance
            
        Returns:
            Resume instance
            
        Raises:
            Resume.DoesNotExist: If resume not found or not owned by user
        """
        try:
            return Resume.objects.only('id', 'user', 'name', 'text_content').get(
                id=resume_id,
                user=user
            )
        except Resume.DoesNotExist:
            raise Resume.DoesNotExist("Resume not found or you don't have permission to access it.")
