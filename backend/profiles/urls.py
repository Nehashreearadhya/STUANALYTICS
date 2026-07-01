from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import StudentProfileViewSet, TeacherProfileViewSet, AdminProfileViewSet

router = DefaultRouter()
router.register(r'students', StudentProfileViewSet, basename='student-profile')
router.register(r'teachers', TeacherProfileViewSet, basename='teacher-profile')
router.register(r'admins', AdminProfileViewSet, basename='admin-profile')

urlpatterns = router.urls
