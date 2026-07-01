from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.db.models import Avg, Window, F, Count
from django.db.models.functions import RowNumber
from django_filters import rest_framework as django_filters
from collections import defaultdict

from .models import Course, Enrollment, Grade, Attendance, Resource
from .serializers import (
    CourseSerializer,
    CourseCreateUpdateSerializer,
    EnrollmentSerializer,
    EnrollmentCreateSerializer,
    GradeSerializer,
    GradeCreateUpdateSerializer,
    AttendanceSerializer,
    AttendanceCreateSerializer,
    BulkAttendanceSerializer,
    ResourceSerializer,
)
from accounts.permissions import IsAdmin, IsTeacherOrAbove, IsStudent

User = get_user_model()


def compute_rank_map(grades_qs):
    """Compute class rank for each (student, course) pair from a grades queryset.
    Returns dict mapping (student_id, course_id) -> (rank, class_size).
    Rank is based on the average percentage per student per course.
    """
    # Group grades by (student_id, course_id) and compute average percentage
    from collections import defaultdict
    student_course_scores = defaultdict(list)
    for g in grades_qs:
        if g.max_score > 0:
            pct = float(g.score / g.max_score * 100)
        else:
            pct = 0.0
        student_course_scores[(g.student_id, g.course_id)].append(pct)

    # Compute average per student per course
    averages = {}
    for (sid, cid), scores in student_course_scores.items():
        averages[(sid, cid)] = sum(scores) / len(scores)

    # Group by course to rank within each course
    course_students = defaultdict(list)
    for (sid, cid), avg in averages.items():
        course_students[cid].append((sid, avg))

    # Rank within each course (highest average = rank 1)
    rank_map = {}
    for cid, student_avgs in course_students.items():
        sorted_students = sorted(student_avgs, key=lambda x: x[1], reverse=True)
        class_size = len(sorted_students)
        for rank_pos, (sid, _) in enumerate(sorted_students, start=1):
            rank_map[(sid, cid)] = (rank_pos, class_size)

    return rank_map


class CourseFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr='icontains')
    code = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.CharFilter()
    teacher = django_filters.NumberFilter(field_name='teacher__id')
    min_credits = django_filters.NumberFilter(field_name='credits', lookup_expr='gte')
    max_credits = django_filters.NumberFilter(field_name='credits', lookup_expr='lte')

    class Meta:
        model = Course
        fields = ['title', 'code', 'status', 'teacher', 'credits']


class CourseViewSet(viewsets.ModelViewSet):
    """Course management viewset."""
    queryset = Course.objects.select_related('teacher').all()
    filterset_class = CourseFilter
    search_fields = ['title', 'code', 'description']
    ordering_fields = ['title', 'code', 'credits', 'created_at']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return CourseCreateUpdateSerializer
        return CourseSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['get'], url_path='students')
    def enrolled_students(self, request, pk=None):
        """List all students enrolled in this course."""
        course = self.get_object()
        enrollments = Enrollment.objects.filter(
            course=course, status=Enrollment.Status.ACTIVE
        ).select_related('student')
        serializer = EnrollmentSerializer(enrollments, many=True)
        return Response({'success': True, 'data': serializer.data})

    @action(detail=True, methods=['get'], url_path='grades')
    def course_grades(self, request, pk=None):
        """List all grades for this course with class rank."""
        course = self.get_object()
        grades = Grade.objects.filter(course=course).select_related('student', 'course')
        rank_map = compute_rank_map(grades)
        serializer = GradeSerializer(grades, many=True, context={'rank_map': rank_map, 'request': request})
        return Response({'success': True, 'data': serializer.data})


class EnrollmentViewSet(viewsets.ModelViewSet):
    """Enrollment management viewset."""
    queryset = Enrollment.objects.select_related('student', 'course').all()
    search_fields = ['student__username', 'student__email', 'course__title']
    ordering_fields = ['enrolled_at', 'status']
    filterset_fields = ['status', 'course', 'student']

    def get_serializer_class(self):
        if self.action == 'create':
            return EnrollmentCreateSerializer
        return EnrollmentSerializer

    def get_permissions(self):
        if self.action in ('create', 'destroy'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    @action(detail=True, methods=['post'], url_path='drop')
    def drop_course(self, request, pk=None):
        """Drop a student from a course."""
        enrollment = self.get_object()
        enrollment.status = Enrollment.Status.DROPPED
        enrollment.save()
        return Response(
            {'success': True, 'message': 'Student dropped from course.'},
            status=status.HTTP_200_OK,
        )


class GradeFilter(django_filters.FilterSet):
    grade_type = django_filters.CharFilter()
    min_score = django_filters.NumberFilter(field_name='score', lookup_expr='gte')
    max_score = django_filters.NumberFilter(field_name='score', lookup_expr='lte')
    course = django_filters.NumberFilter(field_name='course__id')
    student = django_filters.NumberFilter(field_name='student__id')

    class Meta:
        model = Grade
        fields = ['grade_type', 'course', 'student']


class GradeViewSet(viewsets.ModelViewSet):
    """Grade management viewset."""
    queryset = Grade.objects.select_related('student', 'course', 'graded_by').all()
    filterset_class = GradeFilter
    ordering_fields = ['score', 'graded_at', 'created_at']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return GradeCreateUpdateSerializer
        return GradeSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(graded_by=self.request.user)

    def _get_serializer_with_ranks(self, grades):
        """Return serializer with class rank context computed."""
        rank_map = compute_rank_map(grades)
        return GradeSerializer(grades, many=True, context={'rank_map': rank_map, 'request': self.request})

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self._get_serializer_with_ranks(page)
            return self.get_paginated_response(serializer.data)
        serializer = self._get_serializer_with_ranks(queryset)
        return Response({'success': True, 'data': serializer.data})

    @action(detail=False, methods=['get'], url_path='my-grades')
    def my_grades(self, request):
        """Get grades for the authenticated student with class rank."""
        grades = self.queryset.filter(student=request.user)
        grades = self.filter_queryset(grades)
        # Also fetch all grades in same courses for rank computation
        course_ids = grades.values_list('course_id', flat=True).distinct()
        all_course_grades = Grade.objects.filter(course_id__in=course_ids).select_related('student', 'course')
        rank_map = compute_rank_map(all_course_grades)
        serializer = GradeSerializer(grades, many=True, context={'rank_map': rank_map, 'request': request})
        return Response({'success': True, 'data': serializer.data})


class AttendanceViewSet(viewsets.ModelViewSet):
    """Attendance management viewset."""
    queryset = Attendance.objects.select_related('student', 'course', 'marked_by').all()
    filterset_fields = ['student', 'course', 'date', 'status']
    ordering_fields = ['date', 'created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return AttendanceCreateSerializer
        return AttendanceSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(marked_by=self.request.user)

    @action(detail=False, methods=['post'], url_path='bulk')
    def bulk_create(self, request):
        """Bulk create attendance records for a course on a given date."""
        serializer = BulkAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course_id = serializer.validated_data['course_id']
        date = serializer.validated_data['date']
        records = serializer.validated_data['records']

        try:
            course = Course.objects.get(pk=course_id)
        except Course.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Course not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        attendance_objects = []
        for record in records:
            try:
                student = User.objects.get(pk=record['student_id'], role='student')
                attendance_objects.append(
                    Attendance(
                        student=student,
                        course=course,
                        date=date,
                        status=record['status'],
                        notes=record.get('notes', ''),
                        marked_by=request.user,
                    )
                )
            except User.DoesNotExist:
                continue

        created = Attendance.objects.bulk_create(attendance_objects, ignore_conflicts=True)
        return Response(
            {'success': True, 'message': f'{len(created)} attendance records created.'},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['get'], url_path='my-attendance')
    def my_attendance(self, request):
        """Get attendance for the authenticated student."""
        records = self.queryset.filter(student=request.user)
        records = self.filter_queryset(records)
        serializer = AttendanceSerializer(records, many=True)
        return Response({'success': True, 'data': serializer.data})


class ResourceViewSet(viewsets.ModelViewSet):
    """Course resource management viewset."""
    queryset = Resource.objects.select_related('course', 'uploaded_by').all()
    serializer_class = ResourceSerializer
    filterset_fields = ['course', 'resource_type']
    ordering_fields = ['created_at']

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)
