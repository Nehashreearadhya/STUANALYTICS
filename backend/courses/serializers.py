from rest_framework import serializers
from django.utils import timezone
from .models import Course, Enrollment, Grade, Attendance, Resource


class CourseSerializer(serializers.ModelSerializer):
    current_enrollment = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True, default='')
    syllabus_copy = serializers.CharField(source='syllabus', read_only=True, default='')
    fundamentals_outline = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = (
            'id', 'code', 'title', 'description', 'teacher', 'teacher_name',
            'status', 'credits', 'max_students', 'current_enrollment', 'is_full',
            'start_date', 'end_date', 'schedule', 'room', 'syllabus',
            'syllabus_copy', 'fundamentals_outline',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'current_enrollment', 'is_full')

    def get_fundamentals_outline(self, obj) -> str:
        """Generate a fundamentals outline summary from the course data."""
        if obj.syllabus:
            return obj.syllabus
        return (
            f"Fundamentals of {obj.title}: This course covers core concepts and practical "
            f"applications in {obj.code}. Students will develop a strong foundation through "
            f"structured modules, assignments, and collaborative projects across {obj.credits} credit hours."
        )


class CourseCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = (
            'code', 'title', 'description', 'teacher', 'status', 'credits',
            'max_students', 'start_date', 'end_date', 'schedule', 'room', 'syllabus',
        )


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)

    class Meta:
        model = Enrollment
        fields = (
            'id', 'student', 'student_name', 'course', 'course_title',
            'course_code', 'status', 'enrolled_at', 'dropped_at', 'completed_at',
        )
        read_only_fields = ('id', 'enrolled_at', 'dropped_at', 'completed_at')


class EnrollmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = ('student', 'course')

    def validate(self, attrs):
        course = attrs['course']
        student = attrs['student']
        if student.role != 'student':
            raise serializers.ValidationError({'student': 'Only students can enroll in courses.'})
        if Enrollment.objects.filter(student=student, course=course, status=Enrollment.Status.ACTIVE).exists():
            raise serializers.ValidationError({'student': 'Student is already enrolled in this course.'})
        if course.is_full:
            raise serializers.ValidationError({'course': 'Course has reached maximum enrollment.'})
        return attrs


class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)
    percentage = serializers.FloatField(read_only=True)
    letter_grade = serializers.CharField(read_only=True)
    class_rank = serializers.SerializerMethodField()
    class_size = serializers.SerializerMethodField()

    class Meta:
        model = Grade
        fields = (
            'id', 'student', 'student_name', 'course', 'course_code',
            'grade_type', 'title', 'score', 'max_score', 'weight',
            'comments', 'graded_by', 'percentage', 'letter_grade',
            'class_rank', 'class_size',
            'graded_at', 'created_at',
        )
        read_only_fields = ('id', 'graded_by', 'graded_at', 'created_at', 'percentage', 'letter_grade')

    def _get_rank_data(self, obj):
        """Compute class rank from context or cached rank_map."""
        rank_map = self.context.get('rank_map', {})
        key = (obj.student_id, obj.course_id)
        return rank_map.get(key, (None, None))

    def get_class_rank(self, obj) -> int:
        rank, _ = self._get_rank_data(obj)
        return rank

    def get_class_size(self, obj) -> int:
        _, size = self._get_rank_data(obj)
        return size


class GradeCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = (
            'student', 'course', 'grade_type', 'title',
            'score', 'max_score', 'weight', 'comments',
        )


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)

    class Meta:
        model = Attendance
        fields = (
            'id', 'student', 'student_name', 'course', 'course_code',
            'date', 'status', 'notes', 'marked_by',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'marked_by', 'created_at', 'updated_at')


class AttendanceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ('student', 'course', 'date', 'status', 'notes')


class BulkAttendanceSerializer(serializers.Serializer):
    """Serializer for bulk attendance marking."""
    course_id = serializers.IntegerField()
    date = serializers.DateField()
    records = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField(),
        )
    )

    def validate_records(self, value):
        for record in value:
            if 'student_id' not in record or 'status' not in record:
                raise serializers.ValidationError(
                    'Each record must contain student_id and status.'
                )
        return value


class ResourceSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True, default='')

    class Meta:
        model = Resource
        fields = (
            'id', 'course', 'title', 'description', 'resource_type',
            'url', 'file', 'uploaded_by', 'uploaded_by_name', 'created_at',
        )
        read_only_fields = ('id', 'uploaded_by', 'created_at')
