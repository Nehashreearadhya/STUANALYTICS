from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model

from .models import StudentProfile, TeacherProfile, AdminProfile
from .serializers import (
    StudentProfileSerializer,
    StudentProfileUpdateSerializer,
    TeacherProfileSerializer,
    TeacherProfileUpdateSerializer,
    AdminProfileSerializer,
    AdminProfileUpdateSerializer,
)
from accounts.permissions import IsAdmin, IsAdminOrSelf, IsTeacherOrAbove

User = get_user_model()


class StudentProfileViewSet(viewsets.ModelViewSet):
    """Student profile management with role-based access."""
    queryset = StudentProfile.objects.select_related('user').all()

    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return StudentProfileUpdateSerializer
        return StudentProfileSerializer

    def get_permissions(self):
        if self.action == 'list':
            permission_classes = [IsTeacherOrAbove]
        elif self.action == 'destroy':
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    @action(detail=False, methods=['get'], url_path='me')
    def me(self, request):
        """Get the authenticated student's own profile."""
        try:
            profile = StudentProfile.objects.get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response({'success': True, 'data': serializer.data})
        except StudentProfile.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Student profile not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


class TeacherProfileViewSet(viewsets.ModelViewSet):
    """Teacher profile management with role-based access."""
    queryset = TeacherProfile.objects.select_related('user').all()

    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return TeacherProfileUpdateSerializer
        return TeacherProfileSerializer

    def get_permissions(self):
        if self.action == 'list':
            permission_classes = [IsTeacherOrAbove]
        elif self.action == 'destroy':
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    @action(detail=False, methods=['get'], url_path='me')
    def me(self, request):
        """Get the authenticated teacher's own profile."""
        try:
            profile = TeacherProfile.objects.get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response({'success': True, 'data': serializer.data})
        except TeacherProfile.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Teacher profile not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


class AdminProfileViewSet(viewsets.ModelViewSet):
    """Admin profile management."""
    queryset = AdminProfile.objects.select_related('user').all()

    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return AdminProfileUpdateSerializer
        return AdminProfileSerializer

    def get_permissions(self):
        if self.action in ('list', 'destroy'):
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdmin]
        return [perm() for perm in permission_classes]

    @action(detail=False, methods=['get'], url_path='me')
    def me(self, request):
        """Get the authenticated admin's own profile."""
        try:
            profile = AdminProfile.objects.get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response({'success': True, 'data': serializer.data})
        except AdminProfile.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Admin profile not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )
