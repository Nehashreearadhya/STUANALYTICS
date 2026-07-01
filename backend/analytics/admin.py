from django.contrib import admin
from .models import Dashboard, AnalyticsEvent


@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ('name', 'dashboard_type', 'is_active', 'created_at')  # pyright: ignore[reportAssignmentType]
    list_filter = ('dashboard_type', 'is_active')
    search_fields = ('name', 'description')  # pyright: ignore[reportAssignmentType]
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AnalyticsEvent)
class AnalyticsEventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'user', 'session_id', 'timestamp')  # pyright: ignore[reportAssignmentType]
    list_filter = ('event_type', 'timestamp')
    search_fields = ('session_id', 'ip_address')  # pyright: ignore[reportAssignmentType]
    readonly_fields = ('timestamp',)
