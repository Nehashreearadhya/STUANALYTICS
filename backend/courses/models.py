from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Course(models.Model):
    """Course model representing an academic course."""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        ACTIVE = 'active', 'Active'
        COMPLETED = 'completed', 'Completed'
        ARCHIVED = 'archived', 'Archived'

    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    teacher = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='courses_teaching', limit_choices_to={'role': 'teacher'},
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    credits = models.PositiveIntegerField(default=3)
    max_students = models.PositiveIntegerField(default=50)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    schedule = models.CharField(max_length=200, blank=True, default='')
    room = models.CharField(max_length=100, blank=True, default='')
    syllabus = models.TextField(blank=True, default='')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='courses_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'courses'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.code} - {self.title}"

    @property
    def current_enrollment(self):
        return self.enrollments.filter(status=Enrollment.Status.ACTIVE).count()

    @property
    def is_full(self):
        return self.current_enrollment >= self.max_students


class Enrollment(models.Model):
    """Enrollment linking students to courses."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        DROPPED = 'dropped', 'Dropped'
        COMPLETED = 'completed', 'Completed'

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='enrollments',
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='enrollments',
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    dropped_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'enrollments'
        unique_together = ('student', 'course')
        ordering = ['-enrolled_at']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.course.code}"


class Grade(models.Model):
    """Grade record for a student in a specific course."""

    class GradeType(models.TextChoices):
        ASSIGNMENT = 'assignment', 'Assignment'
        QUIZ = 'quiz', 'Quiz'
        MIDTERM = 'midterm', 'Midterm'
        FINAL = 'final', 'Final'
        PROJECT = 'project', 'Project'
        PARTICIPATION = 'participation', 'Participation'

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='grades',
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='grades',
    )
    grade_type = models.CharField(max_length=15, choices=GradeType.choices)
    title = models.CharField(max_length=255)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    max_score = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    comments = models.TextField(blank=True, default='')
    graded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='grades_given',
    )
    graded_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'grades'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.title}: {self.score}/{self.max_score}"

    @property
    def percentage(self):
        if self.max_score > 0:
            return (self.score / self.max_score) * 100
        return 0

    @property
    def letter_grade(self):
        pct = self.percentage
        if pct >= 90:
            return 'A'
        elif pct >= 80:
            return 'B'
        elif pct >= 70:
            return 'C'
        elif pct >= 60:
            return 'D'
        return 'F'


class Attendance(models.Model):
    """Daily attendance record for students."""

    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LATE = 'late', 'Late'
        EXCUSED = 'excused', 'Excused'

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='attendance_records',
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='attendance_records',
    )
    date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PRESENT)
    notes = models.TextField(blank=True, default='')
    marked_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='attendance_marked',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'attendance'
        unique_together = ('student', 'course', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.course.code} - {self.date}: {self.status}"


class Resource(models.Model):
    """Learning resources attached to courses."""

    class ResourceType(models.TextChoices):
        DOCUMENT = 'document', 'Document'
        VIDEO = 'video', 'Video'
        LINK = 'link', 'Link'
        FILE = 'file', 'File'

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='resources')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    resource_type = models.CharField(max_length=10, choices=ResourceType.choices)
    url = models.URLField(blank=True, default='')
    file = models.FileField(upload_to='course_resources/', blank=True, null=True)
    uploaded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='resources_uploaded',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'resources'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.course.code} - {self.title}"
