from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    DashboardViewSet,
    AnalyticsEventViewSet,
    PlatformStatsView,
    GradeDistributionView,
    AttendanceSummaryView,
)

router = DefaultRouter()
router.register(r'dashboards', DashboardViewSet, basename='dashboard')
router.register(r'events', AnalyticsEventViewSet, basename='analytics-event')

urlpatterns = router.urls + [
    path('platform-stats/', PlatformStatsView.as_view(), name='platform-stats'),
    path('grade-distribution/', GradeDistributionView.as_view(), name='grade-distribution'),
    path('attendance-summary/', AttendanceSummaryView.as_view(), name='attendance-summary'),
]
