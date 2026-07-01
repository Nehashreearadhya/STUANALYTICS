from rest_framework import serializers
from .models import StudentProfile, TeacherProfile, AdminProfile
from accounts.serializers import UserSerializer


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = (
            'id', 'user', 'enrollment_date', 'graduation_date', 'student_id',
            'department', 'academic_year', 'gpa', 'attendance_rate',
            'learning_preference', 'bio', 'avatar', 'date_of_birth',
            'address', 'guardian_name', 'guardian_phone',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'attendance_rate')


class StudentProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = (
            'enrollment_date', 'graduation_date', 'department', 'academic_year',
            'learning_preference', 'bio', 'avatar', 'date_of_birth',
            'address', 'guardian_name', 'guardian_phone',
        )


class TeacherProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = TeacherProfile
        fields = (
            'id', 'user', 'employee_id', 'department', 'designation',
            'specialization', 'years_of_experience', 'bio', 'avatar',
            'date_of_birth', 'phone_extension', 'office_location',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class TeacherProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherProfile
        fields = (
            'department', 'designation', 'specialization',
            'years_of_experience', 'bio', 'avatar', 'date_of_birth',
            'phone_extension', 'office_location',
        )


class AdminProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = AdminProfile
        fields = (
            'id', 'user', 'employee_id', 'position', 'department',
            'bio', 'avatar', 'phone_extension', 'office_location',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class AdminProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminProfile
        fields = (
            'position', 'department', 'bio', 'avatar',
            'phone_extension', 'office_location',
        )
