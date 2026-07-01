from rest_framework import serializers
from .models import Dashboard, AnalyticsEvent


class DashboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dashboard
        fields = (
            'id', 'name', 'dashboard_type', 'report_id', 'workspace_id',
            'description', 'is_active', 'allowed_roles', 'embed_config',
            'created_by', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')


class DashboardEmbedSerializer(serializers.Serializer):
    """Serializer for embed token response."""
    report_id = serializers.CharField()
    workspace_id = serializers.CharField()
    embed_url = serializers.URLField()
    access_token = serializers.CharField()
    token_expiry = serializers.CharField()
    report_name = serializers.CharField()


class AnalyticsEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalyticsEvent
        fields = (
            'id', 'user', 'event_type', 'event_data',
            'session_id', 'ip_address', 'timestamp',
        )
        read_only_fields = ('id', 'timestamp')


class AnalyticsEventCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalyticsEvent
        fields = ('event_type', 'event_data', 'session_id')


class PlatformStatsSerializer(serializers.Serializer):
    """Serializer for platform-wide statistics."""
    total_students = serializers.IntegerField()
    total_teachers = serializers.IntegerField()
    total_courses = serializers.IntegerField()
    active_enrollments = serializers.IntegerField()
    avg_attendance_rate = serializers.FloatField()
    avg_gpa = serializers.FloatField()
    events_today = serializers.IntegerField()
    events_this_week = serializers.IntegerField()
