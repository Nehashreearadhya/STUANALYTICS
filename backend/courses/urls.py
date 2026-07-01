from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    CourseViewSet, EnrollmentViewSet, GradeViewSet,
    AttendanceViewSet, ResourceViewSet,
)

router = DefaultRouter()
# Register specific-prefix routes FIRST so they don't get swallowed by the empty prefix
router.register(r'enrollments', EnrollmentViewSet, basename='enrollment')
router.register(r'grades', GradeViewSet, basename='grade')
router.register(r'attendance', AttendanceViewSet, basename='attendance')
router.register(r'resources', ResourceViewSet, basename='resource')
# Register the empty-prefix CourseViewSet LAST so it doesn't hijack sub-paths
router.register(r'', CourseViewSet, basename='course')

urlpatterns = router.urls
