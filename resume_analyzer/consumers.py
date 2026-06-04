"""
WebSocket consumers for real-time updates
"""

import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from .serializers import (
    ResumeSerializer,
    JobDescriptionSerializer,
    AnalysisSerializer,
)
from .models import Resume, JobDescription, Analysis

logger = logging.getLogger(__name__)


class ResumeConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time resume updates"""

    async def connect(self):
        """Handle WebSocket connection"""
        self.room_group_name = 'resumes'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        # Send initial data
        await self.send_initial_data()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if action == 'list':
                await self.send_initial_data()
        except Exception as e:
            logger.error(f"Error receiving message: {e}")

    async def send_initial_data(self):
        """Send initial resume data to client"""
        try:
            resumes = await self.get_resumes()
            await self.send(text_data=json.dumps({
                'type': 'initial_data',
                'resumes': resumes
            }))
        except Exception as e:
            logger.error(f"Error sending initial data: {e}")

    async def resume_update(self, event):
        """Handle resume update event"""
        try:
            await self.send(text_data=json.dumps({
                'type': 'resume_update',
                'action': event['action'],
                'resume': event['resume']
            }))
        except Exception as e:
            logger.error(f"Error sending resume update: {e}")

    @database_sync_to_async
    def get_resumes(self):
        """Get all resumes from database"""
        resumes = Resume.objects.all().select_related('user')
        serializer = ResumeSerializer(resumes, many=True)
        return serializer.data


class JobDescriptionConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time job description updates"""

    async def connect(self):
        """Handle WebSocket connection"""
        self.room_group_name = 'job_descriptions'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        # Send initial data
        await self.send_initial_data()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if action == 'list':
                await self.send_initial_data()
        except Exception as e:
            logger.error(f"Error receiving message: {e}")

    async def send_initial_data(self):
        """Send initial job description data to client"""
        try:
            job_descriptions = await self.get_job_descriptions()
            await self.send(text_data=json.dumps({
                'type': 'initial_data',
                'job_descriptions': job_descriptions
            }))
        except Exception as e:
            logger.error(f"Error sending initial data: {e}")

    async def job_description_update(self, event):
        """Handle job description update event"""
        try:
            await self.send(text_data=json.dumps({
                'type': 'job_description_update',
                'action': event['action'],
                'job_description': event['job_description']
            }))
        except Exception as e:
            logger.error(f"Error sending job description update: {e}")

    @database_sync_to_async
    def get_job_descriptions(self):
        """Get all job descriptions from database"""
        jobs = JobDescription.objects.all().select_related('user')
        serializer = JobDescriptionSerializer(jobs, many=True)
        return serializer.data


class AnalysisConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time analysis updates"""

    async def connect(self):
        """Handle WebSocket connection"""
        self.room_group_name = 'analyses'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        # Send initial data
        await self.send_initial_data()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if action == 'list':
                await self.send_initial_data()
        except Exception as e:
            logger.error(f"Error receiving message: {e}")

    async def send_initial_data(self):
        """Send initial analysis data to client"""
        try:
            analyses = await self.get_analyses()
            await self.send(text_data=json.dumps({
                'type': 'initial_data',
                'analyses': analyses
            }))
        except Exception as e:
            logger.error(f"Error sending initial data: {e}")

    async def analysis_update(self, event):
        """Handle analysis update event"""
        try:
            await self.send(text_data=json.dumps({
                'type': 'analysis_update',
                'action': event['action'],
                'analysis': event['analysis']
            }))
        except Exception as e:
            logger.error(f"Error sending analysis update: {e}")

    @database_sync_to_async
    def get_analyses(self):
        """Get all analyses from database"""
        analyses = Analysis.objects.all().select_related(
            'user', 'resume', 'job_description'
        )
        serializer = AnalysisSerializer(analyses, many=True)
        return serializer.data
