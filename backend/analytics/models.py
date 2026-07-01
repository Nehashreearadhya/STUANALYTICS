from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Dashboard(models.Model):
    """Power BI Dashboard configuration."""

    class DashboardType(models.TextChoices):
        REAL_TIME = 'real_time', 'Real-Time Analytics'
        INTERACTIVE = 'interactive', 'Interactive Charts'
        PREDICTIVE = 'predictive', 'Predictive Metrics'

    name = models.CharField(max_length=255)
    dashboard_type = models.CharField(max_length=15, choices=DashboardType.choices)
    report_id = models.CharField(max_length=255, help_text='Power BI Report ID')
    workspace_id = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    allowed_roles = models.JSONField(
        default=list,
        help_text='List of roles that can access this dashboard, e.g. ["admin", "teacher"]',
    )
    embed_config = models.JSONField(
        default=dict,
        blank=True,
        help_text='Additional Power BI embed configuration',
    )
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='dashboards_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dashboards'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_dashboard_type_display()})"


class AnalyticsEvent(models.Model):
    """Tracks platform analytics events for real-time monitoring."""

    class EventType(models.TextChoices):
        LOGIN = 'login', 'Login'
        PAGE_VIEW = 'page_view', 'Page View'
        QUIZ_COMPLETE = 'quiz_complete', 'Quiz Complete'
        RESOURCE_ACCESS = 'resource_access', 'Resource Access'
        COURSE_ENROLL = 'course_enroll', 'Course Enrollment'
        GRADE_RELEASE = 'grade_release', 'Grade Release'

    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='analytics_events',
    )
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    event_data = models.JSONField(default=dict, blank=True)
    session_id = models.CharField(max_length=255, blank=True, default='')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default='')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'analytics_events'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['event_type', 'timestamp']),
            models.Index(fields=['user', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.event_type} by {self.user} at {self.timestamp}"
