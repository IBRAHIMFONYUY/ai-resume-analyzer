from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Router for ViewSets
router = DefaultRouter()
router.register(r'resumes', views.ResumeViewSet, basename='resume')
router.register(r'job-descriptions', views.JobDescriptionViewSet, basename='job-description')
router.register(r'analyses', views.AnalysisViewSet, basename='analysis')
router.register(r'profiles', views.UserProfileViewSet, basename='profile')
router.register(r'skills', views.SkillsDatabaseViewSet, basename='skills')

app_name = 'resume_analyzer'

urlpatterns = [
    # API endpoints
    path('api/', include(router.urls)),
    
    # Custom endpoints
    path('api/analyze/', views.AnalysisAPIView.as_view(), name='analyze'),
    path('api/upload/', views.FileUploadView.as_view(), name='upload'),
    path('api/analyze-stream/', views.AnalysisStreamView.as_view(), name='analyze-stream'),
    path('api/auth/login/', views.LoginAPIView.as_view(), name='api-login'),
    path('api/auth/signup/', views.SignupAPIView.as_view(), name='api-signup'),
    
    # Frontend
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
]
