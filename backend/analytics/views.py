from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import GenericAPIView
from django.contrib.auth import get_user_model
from django.db.models import Avg, Count
from datetime import timedelta

from django.utils import timezone

from .models import Dashboard, AnalyticsEvent
from .serializers import (
    DashboardSerializer,
    AnalyticsEventSerializer,
    AnalyticsEventCreateSerializer,
    PlatformStatsSerializer,
)
from .powerbi_service import PowerBIService
from accounts.permissions import IsAdmin, IsTeacherOrAbove
from courses.models import Enrollment, Grade, Attendance

User = get_user_model()


class DashboardViewSet(viewsets.ModelViewSet):
    """Power BI Dashboard management viewset."""
    queryset = Dashboard.objects.all()
    serializer_class = DashboardSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role != 'admin' and not self.request.user.is_superuser:
            qs = qs.filter(allowed_roles__contains=[self.request.user.role])
        return qs.filter(is_active=True)

    @action(detail=True, methods=['get'], url_path='embed')
    def get_embed_config(self, request, pk=None):
        """Get Power BI embed configuration for a dashboard."""
        dashboard = self.get_object()
        try:
            powerbi = PowerBIService()
            embed_config = powerbi.get_embed_config(
                report_id=dashboard.report_id,
                workspace_id=dashboard.workspace_id or None,
            )
            return Response({
                'success': True,
                'data': embed_config,
            })
        except Exception as e:
            return Response(
                {'success': False, 'message': f'Failed to get embed config: {str(e)}'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class AnalyticsEventViewSet(viewsets.ModelViewSet):
    """Analytics event tracking viewset."""
    queryset = AnalyticsEvent.objects.all()
    filterset_fields = ['event_type', 'user', 'timestamp']
    ordering_fields = ['timestamp']

    def get_serializer_class(self):
        if self.action == 'create':
            return AnalyticsEventCreateSerializer
        return AnalyticsEventSerializer

    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [IsAuthenticated]
        elif self.action in ('list', 'retrieve'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAdmin]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user,
            ip_address=self.request.META.get('REMOTE_ADDR'),
            user_agent=self.request.META.get('HTTP_USER_AGENT', ''),
        )


class PlatformStatsView(GenericAPIView):
    """Platform-wide statistics for dashboards."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = PlatformStatsSerializer

    def get(self, request):
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)

        from courses.models import Course
        from profiles.models import StudentProfile

        total_students = User.objects.filter(role='student', is_active=True).count()
        total_teachers = User.objects.filter(role='teacher', is_active=True).count()
        total_courses = Course.objects.filter(status='active').count()
        active_enrollments = Enrollment.objects.filter(status='active').count()

        avg_attendance = StudentProfile.objects.aggregate(
            avg_rate=Avg('attendance_rate')
        )['avg_rate'] or 0.0

        avg_gpa = StudentProfile.objects.aggregate(
            avg_gpa=Avg('gpa')
        )['avg_gpa'] or 0.0

        events_today = AnalyticsEvent.objects.filter(
            timestamp__date=today
        ).count()
        events_this_week = AnalyticsEvent.objects.filter(
            timestamp__date__gte=week_ago
        ).count()

        data = {
            'total_students': total_students,
            'total_teachers': total_teachers,
            'total_courses': total_courses,
            'active_enrollments': active_enrollments,
            'avg_attendance_rate': float(avg_attendance),
            'avg_gpa': float(avg_gpa),
            'events_today': events_today,
            'events_this_week': events_this_week,
        }
        serializer = self.get_serializer(data)
        return Response({'success': True, 'data': serializer.data})


class GradeDistributionView(GenericAPIView):
    """Grade distribution analytics for courses."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = PlatformStatsSerializer  # placeholder for schema

    def get(self, request):
        from collections import Counter
        course_id = request.query_params.get('course_id')
        if not course_id:
            return Response(
                {'success': False, 'message': 'course_id parameter is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        grades = Grade.objects.filter(course_id=course_id)
        grade_counter = Counter()
        for grade in grades:
            grade_counter[grade.letter_grade] += 1

        distribution = [
            {'letter': letter, 'count': count}
            for letter, count in sorted(grade_counter.items())
        ]
        return Response({'success': True, 'data': distribution})


class AttendanceSummaryView(GenericAPIView):
    """Attendance summary analytics."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = PlatformStatsSerializer  # placeholder for schema

    def get(self, request):
        course_id = request.query_params.get('course_id')
        if not course_id:
            return Response(
                {'success': False, 'message': 'course_id parameter is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        attendance_records = Attendance.objects.filter(course_id=course_id)
        summary = attendance_records.values('status').annotate(count=Count('id'))
        total = attendance_records.count()

        data = {
            'total_records': total,
            'breakdown': list(summary),
            'attendance_rate': round(
                (attendance_records.filter(status__in=['present', 'late']).count() / max(total, 1)) * 100, 2
            ),
        }
        return Response({'success': True, 'data': data})
