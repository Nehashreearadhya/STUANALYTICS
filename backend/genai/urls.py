from django.urls import path
from .views import (
    GenerateReportCardView,
    GenerateStudyRecommendationsView,
    GenericGenerateView,
)

urlpatterns = [
    path('report-card/', GenerateReportCardView.as_view(), name='generate-report-card'),
    path('study-recommendations/', GenerateStudyRecommendationsView.as_view(), name='generate-study-recommendations'),
    path('generate/', GenericGenerateView.as_view(), name='generic-generate'),
]
