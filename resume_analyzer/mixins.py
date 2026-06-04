"""
Mixins for common functionality across views
"""

from rest_framework import permissions
from rest_framework.response import Response
from rest_framework import status


class UserFilteredQuerysetMixin:
    """Mixin to filter querysets by authenticated user"""
    
    def get_user_queryset(self, model):
        """Get queryset filtered by authenticated user"""
        if self.request.user.is_authenticated:
            return model.objects.filter(user=self.request.user)
        # For anonymous users, return all objects (public access)
        return model.objects.all()
    
    def get_object_with_user(self, model, pk):
        """Get object ensuring user ownership"""
        if self.request.user.is_authenticated:
            from django.shortcuts import get_object_or_404
            return get_object_or_404(
                model,
                id=pk,
                user=self.request.user
            )
        # For anonymous users, get object without user filter
        from django.shortcuts import get_object_or_404
        return get_object_or_404(model, id=pk)


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Custom permission to only allow owners of an object to edit it"""
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object.
        return obj.user == request.user


class IsAuthenticatedOrReadOnly(permissions.BasePermission):
    """Custom permission to allow read access to unauthenticated users"""
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated
