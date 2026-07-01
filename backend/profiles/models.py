from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class StudentProfile(models.Model):
    """Extended profile for students with academic tracking."""

    class LearningPreference(models.TextChoices):
        VISUAL = 'visual', 'Visual'
        AUDITORY = 'auditory', 'Auditory'
        READING = 'reading', 'Reading/Writing'
        KINESTHETIC = 'kinesthetic', 'Kinesthetic'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    enrollment_date = models.DateField(null=True, blank=True)
    graduation_date = models.DateField(null=True, blank=True)
    student_id = models.CharField(max_length=50, unique=True, blank=True, default='')
    department = models.CharField(max_length=100, blank=True, default='')
    academic_year = models.CharField(max_length=20, blank=True, default='')
    gpa = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    learning_preference = models.CharField(
        max_length=15,
        choices=LearningPreference.choices,
        blank=True,
        default='',
    )
    bio = models.TextField(blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/students/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True, default='')
    guardian_name = models.CharField(max_length=200, blank=True, default='')
    guardian_phone = models.CharField(max_length=20, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'student_profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f"Student Profile: {self.user.get_full_name()}"


class TeacherProfile(models.Model):
    """Extended profile for teachers with class and subject management."""

    class Department(models.TextChoices):
        SCIENCE = 'science', 'Science'
        MATHEMATICS = 'mathematics', 'Mathematics'
        HUMANITIES = 'humanities', 'Humanities'
        TECHNOLOGY = 'technology', 'Technology'
        ARTS = 'arts', 'Arts'
        BUSINESS = 'business', 'Business'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    employee_id = models.CharField(max_length=50, unique=True, blank=True, default='')
    department = models.CharField(
        max_length=20,
        choices=Department.choices,
        blank=True,
        default='',
    )
    designation = models.CharField(max_length=100, blank=True, default='')
    specialization = models.CharField(max_length=200, blank=True, default='')
    years_of_experience = models.PositiveIntegerField(default=0)
    bio = models.TextField(blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/teachers/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    phone_extension = models.CharField(max_length=20, blank=True, default='')
    office_location = models.CharField(max_length=200, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'teacher_profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f"Teacher Profile: {self.user.get_full_name()}"


class AdminProfile(models.Model):
    """Extended profile for administrators."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    employee_id = models.CharField(max_length=50, unique=True, blank=True, default='')
    position = models.CharField(max_length=100, blank=True, default='')
    department = models.CharField(max_length=100, blank=True, default='')
    bio = models.TextField(blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/admins/', blank=True, null=True)
    phone_extension = models.CharField(max_length=20, blank=True, default='')
    office_location = models.CharField(max_length=200, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'admin_profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f"Admin Profile: {self.user.get_full_name()}"
