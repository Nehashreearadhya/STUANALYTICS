from rest_framework.permissions import BasePermission
from django.contrib.auth import get_user_model

User = get_user_model()


class IsAdmin(BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        return request.user and (request.user.role == User.Role.ADMIN or request.user.is_superuser)


class IsTeacherOrAbove(BasePermission):
    """Allow access to teachers and admins."""

    def has_permission(self, request, view):
        return request.user and request.user.role in (
            User.Role.ADMIN, User.Role.TEACHER,
        ) or (request.user and request.user.is_superuser)


class IsStudent(BasePermission):
    """Allow access only to students."""

    def has_permission(self, request, view):
        return request.user and request.user.role == User.Role.STUDENT


class IsAdminOrSelf(BasePermission):
    """Allow access to admins or the user themselves."""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.user.role == User.Role.ADMIN or request.user.is_superuser:
            return True
        return obj == request.user


class IsOwnerOrAdmin(BasePermission):
    """Allow access to the owner of the object or admins."""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.user.role == User.Role.ADMIN or request.user.is_superuser:
            return True
        # Works for objects with a `user` field
        return getattr(obj, 'user', None) == request.user
