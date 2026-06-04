"""
WebSocket routing configuration
"""

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/resumes/$', consumers.ResumeConsumer.as_asgi()),
    re_path(r'ws/job-descriptions/$', consumers.JobDescriptionConsumer.as_asgi()),
    re_path(r'ws/analyses/$', consumers.AnalysisConsumer.as_asgi()),
]
