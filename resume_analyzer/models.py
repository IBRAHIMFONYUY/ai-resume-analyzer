from django.db import models
from django.contrib.auth.models import User
import uuid

# ==========================================
# Resume
# ==========================================


class Resume(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="resumes",
        db_index=True,
    )

    name = models.CharField(max_length=200, db_index=True)
    file = models.FileField(upload_to="resumes/", null=True, blank=True)

    text_content = models.TextField()

    skills_extracted = models.JSONField(default=list, blank=True)
    experience_extracted = models.JSONField(default=list, blank=True)
    education_extracted = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return self.name


# ==========================================
# Job Description
# ==========================================


class JobDescription(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="job_descriptions",
        db_index=True,
    )

    title = models.CharField(max_length=200, db_index=True)
    company = models.CharField(max_length=200, blank=True, db_index=True)

    category = models.CharField(
        max_length=100,
        db_index=True,
        choices=[
            ("IT", "IT & Software"),
            ("Healthcare", "Healthcare"),
            ("Finance", "Finance"),
            ("Marketing", "Marketing"),
            ("Engineering", "Engineering"),
            ("Education", "Education"),
            ("Sales", "Sales"),
            ("Design", "Design"),
            ("Other", "Other"),
        ],
    )

    experience_level = models.CharField(
        max_length=50,
        db_index=True,
        choices=[
            ("Entry", "Entry Level"),
            ("Mid", "Mid Level"),
            ("Senior", "Senior Level"),
            ("Lead", "Lead/Principal"),
            ("Executive", "Executive"),
        ],
    )

    description = models.TextField()

    skills_required = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["company"]),
        ]

    def __str__(self):
        return f"{self.title} at {self.company or 'Unknown'}"


# ==========================================
# Analysis (OPTIMIZED HEAVY MODEL)
# ==========================================


class Analysis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="analyses",
        db_index=True,
    )

    resume = models.ForeignKey(
        Resume, on_delete=models.CASCADE, related_name="analyses", db_index=True
    )

    job_description = models.ForeignKey(
        JobDescription, on_delete=models.CASCADE, related_name="analyses", db_index=True
    )

    # =====================================================
    # AI FEEDBACK
    # =====================================================

    ai_feedback = models.JSONField(null=True, blank=True)

    # =====================================================
    # CORE SCORING
    # =====================================================

    ats_score = models.IntegerField(default=0, db_index=True)

    semantic_score = models.FloatField(default=0.0)

    skills_score = models.IntegerField(default=0)

    career_level = models.CharField(max_length=50, default="Unknown")

    # =====================================================
    # SKILLS
    # =====================================================

    skills_matched = models.JSONField(default=list, blank=True)

    skills_missing = models.JSONField(default=list, blank=True)

    keyword_match = models.JSONField(default=dict, blank=True)

    # =====================================================
    # EDUCATION + EXPERIENCE
    # =====================================================

    education_match = models.JSONField(default=dict, blank=True)

    experience_match = models.JSONField(default=dict, blank=True)

    education_analysis = models.JSONField(default=dict, blank=True)

    experience_analysis = models.JSONField(default=dict, blank=True)

    # =====================================================
    # ADVANCED ANALYSIS
    # =====================================================

    relevance_analysis = models.JSONField(default=dict, blank=True)

    seniority_analysis = models.JSONField(default=dict, blank=True)

    # =====================================================
    # IMPROVEMENTS
    # =====================================================

    recommendations = models.JSONField(default=list, blank=True)

    optimization_tips = models.JSONField(default=list, blank=True)

    # =====================================================
    # META
    # =====================================================

    processing_time = models.FloatField(default=0.0)

    analysis_version = models.CharField(max_length=20, default="2.0")

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(fields=["ats_score"]),
            models.Index(fields=["career_level"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.resume.name} → {self.job_description.title}"


# ==========================================
# User Profile
# ==========================================


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    target_role = models.CharField(max_length=200, blank=True)
    target_industry = models.CharField(max_length=100, blank=True)

    experience_years = models.IntegerField(default=0)

    key_skills = models.JSONField(default=list, blank=True)

    resume_summary = models.TextField(blank=True)
    career_goals = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}"


# ==========================================
# Skills Database (OPTIMIZED FOR MATCHING)
# ==========================================


class SkillsDatabase(models.Model):
    name = models.CharField(max_length=100, unique=True, db_index=True)

    category = models.CharField(
        max_length=50,
        db_index=True,
        choices=[
            ("Technical", "Technical Skills"),
            ("Soft", "Soft Skills"),
            ("Tool", "Tools & Software"),
            ("Language", "Programming Languages"),
            ("Framework", "Frameworks"),
            ("Database", "Databases"),
            ("Cloud", "Cloud Services"),
            ("Methodology", "Methodologies"),
        ],
    )

    synonyms = models.JSONField(default=list, blank=True)

    importance_weight = models.FloatField(default=1.0, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-importance_weight"]

    def __str__(self):
        return self.name
