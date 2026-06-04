import logging
import time
import json

from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import StreamingHttpResponse, JsonResponse
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User


from django.views import View
from django.http import StreamingHttpResponse

from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import (
    FormParser,
    JSONParser,
    MultiPartParser,
)
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import UserRateThrottle
from rest_framework import mixins, viewsets


from .ai_engine import get_resume_analyzer
from .file_processor import FileProcessor
from .mixins import (
    IsAuthenticatedOrReadOnly,
    UserFilteredQuerysetMixin,
)
from .models import (
    Analysis,
    JobDescription,
    Resume,
    SkillsDatabase,
    UserProfile,
)
from .serializers import (
    AnalysisSerializer,
    JobDescriptionSerializer,
    ResumeSerializer,
    SkillsDatabaseSerializer,
    UserProfileSerializer,
)

logger = logging.getLogger(__name__)


# ==========================================
# Throttling
# ==========================================


class AnalysisThrottle(UserRateThrottle):
    rate = "20/hour"


class UploadThrottle(UserRateThrottle):
    rate = "10/hour"


# ==========================================
# Resume ViewSet
# ==========================================


class ResumeViewSet(
    UserFilteredQuerysetMixin,
    viewsets.ModelViewSet,
):

    serializer_class = ResumeSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    permission_classes = [permissions.IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "name",
        "created_at",
    ]

    search_fields = [
        "name",
        "text_content",
    ]

    ordering_fields = [
        "created_at",
        "name",
    ]

    ordering = ["-created_at"]

    # --------------------------------------

    def get_queryset(self):

        return self.get_user_queryset(Resume).select_related("user")

    # --------------------------------------

    def create(self, request, *args, **kwargs):
        """Handle resume creation with file or text content"""
        try:
            data = request.data.copy()

            name = data.get("name", "Untitled Resume")
            text_content = data.get("text_content", "")

            uploaded_file = request.FILES.get("file")

            # Handle uploaded file
            if uploaded_file:
                from .file_processor import FileProcessor

                processor = FileProcessor()

                if not processor.validate_file(uploaded_file):
                    return Response(
                        {"error": "Invalid file"}, status=status.HTTP_400_BAD_REQUEST
                    )

                text_content = processor.extract_text(uploaded_file)

            # Validation
            if not text_content or not text_content.strip():
                return Response(
                    {"error": "Resume text could not be extracted or is empty"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Create resume
            resume = Resume.objects.create(
                user=request.user,
                name=name,
                file=uploaded_file if uploaded_file else None,
                text_content=text_content,
            )

            serializer = self.get_serializer(resume)

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.exception("Resume creation failed")

            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # --------------------------------------

    def get_object(self):

        return self.get_object_with_user(
            Resume,
            self.kwargs["pk"],
        )

    # --------------------------------------

    def update(self, request, *args, **kwargs):
        """Handle resume update with file or text content"""
        instance = self.get_object()

        try:
            data = request.data.copy()

            uploaded_file = request.FILES.get("file")

            if uploaded_file:
                from .file_processor import FileProcessor

                processor = FileProcessor()

                if not processor.validate_file(uploaded_file):
                    return Response(
                        {"error": "Invalid file"}, status=status.HTTP_400_BAD_REQUEST
                    )

                instance.file = uploaded_file
                instance.text_content = processor.extract_text(uploaded_file)

            if "name" in data:
                instance.name = data["name"]

            if "text_content" in data:
                instance.text_content = data["text_content"]

            instance.save()

            return Response(self.get_serializer(instance).data)

        except Exception as e:
            logger.exception("Resume update failed")

            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # --------------------------------------

    @action(
        detail=True,
        methods=["post"],
        throttle_classes=[AnalysisThrottle],
    )
    def analyze(self, request, pk=None):

        resume = self.get_object()

        job_id = request.data.get("job_description_id")

        if not job_id:

            return Response(
                {"error": "job_description_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:

            job_description = JobDescription.objects.get(
                id=job_id,
            )

        except JobDescription.DoesNotExist:

            return Response(
                {"error": "Job description not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        analyzer = get_resume_analyzer()

        start = time.time()

        result = analyzer.analyze_resume(
            resume,
            job_description,
        )

        processing_time = round(
            time.time() - start,
            3,
        )

        with transaction.atomic():

            analysis = Analysis.objects.create(
                user=request.user,
                resume=resume,
                job_description=job_description,
                ats_score=result["score"],
                skills_matched=result["skills_matched"],
                skills_missing=result["skills_missing"],
                recommendations=result["recommendations"],
                optimization_tips=result["optimization_tips"],
                processing_time=processing_time,
            )

        return Response(
            AnalysisSerializer(analysis).data,
            status=status.HTTP_201_CREATED,
        )


# ==========================================
# Job Description ViewSet
# ==========================================


class JobDescriptionViewSet(
    UserFilteredQuerysetMixin,
    viewsets.ModelViewSet,
):

    serializer_class = JobDescriptionSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    permission_classes = [permissions.IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "title",
        "company",
        "category",
        "experience_level",
    ]

    search_fields = [
        "title",
        "company",
        "description",
    ]

    ordering = ["-created_at"]

    # --------------------------------------

    def get_queryset(self):

        return self.get_user_queryset(JobDescription).select_related("user")

    # --------------------------------------

    def perform_create(self, serializer):

        serializer.save(
            user=(self.request.user if self.request.user.is_authenticated else None)
        )

    # --------------------------------------

    def get_object(self):

        return self.get_object_with_user(
            JobDescription,
            self.kwargs["pk"],
        )


# ==========================================
# Analysis ViewSet
# ==========================================


class AnalysisViewSet(
    UserFilteredQuerysetMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):

    serializer_class = AnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        return self.get_user_queryset(Analysis).select_related(
            "user",
            "resume",
            "job_description",
        )

    def get_object(self):

        return self.get_object_with_user(
            Analysis,
            self.kwargs["pk"],
        )


# ==========================================
# User Profile
# ==========================================


class UserProfileViewSet(
    UserFilteredQuerysetMixin,
    viewsets.ModelViewSet,
):

    serializer_class = UserProfileSerializer

    permission_classes = [permissions.IsAuthenticated]

    # --------------------------------------

    def get_queryset(self):

        return self.get_user_queryset(UserProfile)

    # --------------------------------------

    def get_object(self):

        profile, _ = UserProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                "target_role": "",
                "target_industry": "",
                "experience_years": 0,
                "key_skills": [],
                "resume_summary": "",
                "career_goals": "",
            },
        )

        return profile

    # --------------------------------------

    def list(self, request, *args, **kwargs):
        """Override list to ensure profile exists for authenticated user"""
        # Ensure profile exists before returning list
        profile, _ = UserProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "target_role": "",
                "target_industry": "",
                "experience_years": 0,
                "key_skills": [],
                "resume_summary": "",
                "career_goals": "",
            },
        )
        return super().list(request, *args, **kwargs)

    # --------------------------------------

    @action(detail=False, methods=['put', 'patch'])
    def me(self, request):
        """Custom action to get/update current user's profile"""
        profile = self.get_object()
        
        if request.method in ['PUT', 'PATCH']:
            try:
                data = request.data.copy()
                
                # Update profile fields
                if "target_role" in data:
                    profile.target_role = data["target_role"]
                if "target_industry" in data:
                    profile.target_industry = data["target_industry"]
                if "experience_years" in data:
                    profile.experience_years = int(data["experience_years"])
                if "key_skills" in data:
                    # Handle both array and comma-separated string
                    if isinstance(data["key_skills"], str):
                        profile.key_skills = [s.strip() for s in data["key_skills"].split(",") if s.strip()]
                    else:
                        profile.key_skills = data["key_skills"]
                if "resume_summary" in data:
                    profile.resume_summary = data["resume_summary"]
                if "career_goals" in data:
                    profile.career_goals = data["career_goals"]
                
                # Update user fields if provided
                if "first_name" in data:
                    profile.user.first_name = data["first_name"]
                if "last_name" in data:
                    profile.user.last_name = data["last_name"]
                
                profile.user.save()
                profile.save()
                
                return Response(self.get_serializer(profile).data)
                
            except Exception as e:
                logger.exception("Profile update failed")
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(self.get_serializer(profile).data)

    # --------------------------------------

    def update(self, request, *args, **kwargs):
        """Handle profile update with user data"""
        instance = self.get_object()
        
        try:
            data = request.data.copy()
            
            # Update profile fields
            if "target_role" in data:
                instance.target_role = data["target_role"]
            if "target_industry" in data:
                instance.target_industry = data["target_industry"]
            if "experience_years" in data:
                instance.experience_years = int(data["experience_years"])
            if "key_skills" in data:
                # Handle both array and comma-separated string
                if isinstance(data["key_skills"], str):
                    instance.key_skills = [s.strip() for s in data["key_skills"].split(",") if s.strip()]
                else:
                    instance.key_skills = data["key_skills"]
            if "resume_summary" in data:
                instance.resume_summary = data["resume_summary"]
            if "career_goals" in data:
                instance.career_goals = data["career_goals"]
            
            # Update user fields if provided
            if "first_name" in data:
                instance.user.first_name = data["first_name"]
            if "last_name" in data:
                instance.user.last_name = data["last_name"]
            
            instance.user.save()
            instance.save()
            
            return Response(self.get_serializer(instance).data)
            
        except Exception as e:
            logger.exception("Profile update failed")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ==========================================
# Skills Database
# ==========================================


class SkillsDatabaseViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = SkillsDatabaseSerializer

    queryset = SkillsDatabase.objects.all()

    permission_classes = [permissions.AllowAny]


# ==========================================
# File Upload API
# ==========================================


class FileUploadView(APIView):

    parser_classes = [
        MultiPartParser,
        FormParser,
    ]

    permission_classes = [permissions.IsAuthenticated]

    throttle_classes = [UploadThrottle]

    # --------------------------------------

    def post(self, request):

        uploaded_file = request.FILES.get("file")

        if not uploaded_file:

            return Response(
                {"error": "No file uploaded"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        processor = FileProcessor()

        if not processor.validate_file(uploaded_file):

            return Response(
                {"error": "Invalid file"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:

            text_content = processor.extract_text(uploaded_file)

            with transaction.atomic():

                resume = Resume.objects.create(
                    user=request.user,
                    name=request.data.get(
                        "name",
                        uploaded_file.name,
                    ),
                    file=uploaded_file,
                    text_content=text_content,
                )

            serializer = ResumeSerializer(resume)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED,
            )

        except Exception as e:

            logger.exception("File upload failed")

            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ==========================================
# Standalone Analysis API
# ==========================================


class AnalysisAPIView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    throttle_classes = [AnalysisThrottle]

    # --------------------------------------

    def post(self, request):

        resume_id = request.data.get("resume_id")

        job_id = request.data.get("job_description_id")

        if not resume_id or not job_id:

            return Response(
                {"error": "resume_id and " "job_description_id " "are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:

            resume = Resume.objects.get(
                id=resume_id,
            )

            job_description = JobDescription.objects.get(
                id=job_id,
            )

        except Resume.DoesNotExist:

            return Response(
                {"error": "Resume not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        except JobDescription.DoesNotExist:

            return Response(
                {"error": "Job description not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        analyzer = get_resume_analyzer()

        start = time.time()

        result = analyzer.analyze_resume(
            resume,
            job_description,
        )

        processing_time = round(
            time.time() - start,
            3,
        )

        analysis = Analysis.objects.create(
            user=request.user if request.user.is_authenticated else None,
            resume=resume,
            job_description=job_description,
            ats_score=result["score"],
            skills_matched=result["skills_matched"],
            skills_missing=result["skills_missing"],
            recommendations=result["recommendations"],
            optimization_tips=result["optimization_tips"],
            processing_time=processing_time,
        )

        return Response(
            {
                "analysis_id": str(analysis.id),
                **result,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip()
        password = request.data.get("password", "")

        if not email or not password:
            return Response(
                {"error": "Both email and password are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        authenticated_user = authenticate(request, username=user.username, password=password)
        if authenticated_user is not None:
            if authenticated_user.is_active:
                login(request, authenticated_user)
                return Response(
                    {
                        "message": "Login successful",
                        "user": {
                            "id": authenticated_user.id,
                            "email": authenticated_user.email,
                            "fullname": f"{authenticated_user.first_name} {authenticated_user.last_name}".strip() or authenticated_user.username
                        }
                    },
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {"error": "Account is inactive."},
                    status=status.HTTP_403_FORBIDDEN
                )
        else:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )


class SignupAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        fullname = request.data.get("fullname", "").strip()
        email = request.data.get("email", "").strip()
        password = request.data.get("password", "")

        if not fullname or not email or not password:
            return Response(
                {"error": "All fields (fullname, email, password) are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(password) < 8:
            return Response(
                {"error": "Password must be at least 8 characters long."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(email=email).exists() or User.objects.filter(username=email).exists():
            return Response(
                {"error": "An account with this email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        name_parts = fullname.split(" ", 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name
                )
                UserProfile.objects.get_or_create(user=user)
                
                authenticated_user = authenticate(request, username=email, password=password)
                if authenticated_user:
                    login(request, authenticated_user)

                return Response(
                    {
                        "message": "User created and logged in successfully.",
                        "user": {
                            "id": user.id,
                            "email": user.email,
                            "fullname": fullname
                        }
                    },
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            return Response(
                {"error": f"An error occurred while creating your account: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ==========================================
# Frontend Dashboard & Auth Views
# ==========================================


def login_view(request):
    if request.user.is_authenticated:
        return redirect('resume_analyzer:dashboard')
    return render(request, "resume_analyzer/login.html")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('resume_analyzer:dashboard')
    return render(request, "resume_analyzer/signup.html")


def logout_view(request):
    logout(request)
    return redirect('resume_analyzer:login')


@login_required(login_url='resume_analyzer:login')
def dashboard_view(request):

    return render(
        request,
        "resume_analyzer/dashboard.html",
    )


# ==========================================
# SSE Streaming Analysis Progress
# ==========================================


class AnalysisStreamView(LoginRequiredMixin, View):
    login_url = '/login/'

    def get(self, request):
        resume_id = request.GET.get("resume_id")
        job_id = request.GET.get("job_description_id")

        if not resume_id or not job_id:
            return JsonResponse(
                {"error": "resume_id and job_description_id are required"}, status=400
            )

        def event_stream():
            try:
                resume = Resume.objects.get(id=resume_id)
                job = JobDescription.objects.get(id=job_id)

                yield f"data: {json.dumps({'progress': 10, 'message': 'Extracting...'})}\n\n"

                time.sleep(0.5)

                yield f"data: {json.dumps({'progress': 50, 'message': 'Matching...'})}\n\n"

                result = get_resume_analyzer().analyze_resume(resume, job)

                # yield f"data: {json.dumps({'progress': 70, 'message': 'Generating AI feedback...'})}\n\n"

                # try:
                #     ai_feedback = get_resume_analyzer().generate_ai_feedback(
                #         resume.text_content,
                #         job,
                #         result
                #     )
                # except Exception as e:
                #     ai_feedback = f"AI feedback failed: {str(e)}"

                # result["ai_feedback"] = ai_feedback
                # yield f"data: {json.dumps({
                #     'progress': 80,
                #     'message': 'AI feedback ready',
                #     'ai_feedback': ai_feedback
                # })}\n\n"

                analysis = Analysis.objects.create(
                    user=request.user,
                    resume=resume,
                    job_description=job,
                    ats_score=result["score"],
                    semantic_score=result["semantic_score"],
                    career_level=result["career_level"],
                    skills_matched=result["skills_matched"],
                    skills_missing=result["skills_missing"],
                    keyword_match=result["detailed_analysis"]["keyword_density"],
                    education_match=result["education_match"],
                    experience_match=result["experience_match"],
                    education_analysis=result["education_analysis"],
                    experience_analysis=result["experience_analysis"],
                    relevance_analysis=result["relevance_analysis"],
                    seniority_analysis=result["seniority_analysis"],
                    recommendations=result["recommendations"],
                    optimization_tips=result["optimization_tips"],
                    processing_time=result["processing_time"],
                )

                yield f"data: {json.dumps({'progress': 100, 'result': AnalysisSerializer(analysis).data, 'ai_feedback': None})}\n\n"

            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"

        response = StreamingHttpResponse(
            event_stream(), content_type="text/event-stream"
        )

        response["Cache-Control"] = "no-cache"
        response["X-Accel-Buffering"] = "no"

        return response
