from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import FeedbackViewSet, SurveyViewSet

router = DefaultRouter()
# Register specific-prefix routes FIRST
router.register(r'surveys', SurveyViewSet, basename='survey')
# Register the empty-prefix FeedbackViewSet LAST
router.register(r'', FeedbackViewSet, basename='feedback')

urlpatterns = router.urls
