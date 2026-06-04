from django.contrib import admin
from .models import Resume, JobDescription, Analysis, UserProfile, SkillsDatabase


# ==========================================
# Resume Admin
# ==========================================

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'created_at', 'updated_at']
    list_filter = ['created_at', 'user']
    search_fields = ['name', 'text_content']

    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']

    list_select_related = ['user']  

    fieldsets = (
        ("Basic Info", {
            "fields": ("name", "user", "file", "text_content")
        }),
        ("Metadata", {
            "fields": ("id", "created_at", "updated_at"),
        }),
    )


# ==========================================
# Job Description Admin
# ==========================================

@admin.register(JobDescription)
class JobDescriptionAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'category', 'experience_level', 'created_at']
    list_filter = ['category', 'experience_level', 'created_at']
    search_fields = ['title', 'company', 'description']

    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']

    list_select_related = ['user']

    fieldsets = (
        ("Job Info", {
            "fields": ("title", "company", "category", "experience_level", "description")
        }),
        ("System", {
            "fields": ("user", "id", "created_at", "updated_at")
        }),
    )


# ==========================================
# Analysis Admin (IMPORTANT OPTIMIZATION)
# ==========================================

@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ['resume', 'job_description', 'ats_score', 'processing_time', 'created_at']
    list_filter = ['ats_score', 'created_at']
    search_fields = ['resume__name', 'job_description__title']

    readonly_fields = [
        'id',
        'created_at',
        'ats_score',
        'skills_matched',
        'skills_missing',
        'recommendations',
        'optimization_tips',
        'processing_time',
    ]

    ordering = ['-created_at']

    list_select_related = ['resume', 'job_description', 'user']

    fieldsets = (
        ("Relations", {
            "fields": ("user", "resume", "job_description")
        }),
        ("AI Results", {
            "fields": (
                "ats_score",
                "skills_matched",
                "skills_missing",
                "recommendations",
                "optimization_tips",
                "processing_time",
            )
        }),
        ("Meta", {
            "fields": ("id", "created_at")
        }),
    )


# ==========================================
# User Profile Admin
# ==========================================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'target_role', 'target_industry', 'experience_years']
    list_filter = ['target_industry', 'experience_years']
    search_fields = ['user__username', 'target_role']

    list_select_related = ['user']

    fieldsets = (
        ("User", {
            "fields": ("user",)
        }),
        ("Career Info", {
            "fields": (
                "target_role",
                "target_industry",
                "experience_years",
                "key_skills",
                "resume_summary",
                "career_goals",
            )
        }),
    )


# ==========================================
# Skills Database Admin
# ==========================================

@admin.register(SkillsDatabase)
class SkillsDatabaseAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'importance_weight']
    list_filter = ['category']
    search_fields = ['name']

    ordering = ['-importance_weight']

    fieldsets = (
        ("Skill Info", {
            "fields": ("name", "category", "importance_weight")
        }),
    )