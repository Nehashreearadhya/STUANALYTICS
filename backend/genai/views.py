from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import GenericAPIView
from django.contrib.auth import get_user_model

from .serializers import (
    ReportCardRequestSerializer,
    StudyRecommendationRequestSerializer,
    GenericGenerationSerializer,
    GenerationResultSerializer,
)
from .services import GenAIService
from accounts.permissions import IsAdmin, IsTeacherOrAbove

User = get_user_model()


class GenerateReportCardView(GenericAPIView):
    """Generate an AI-powered report card summary."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = ReportCardRequestSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        student_id = serializer.validated_data['student_id']
        provider = serializer.validated_data.get('provider', 'openai')

        try:
            student = User.objects.get(pk=student_id, role='student')
        except User.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Student not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        from courses.models import Grade
        from profiles.models import StudentProfile

        grades_qs = Grade.objects.filter(student=student).select_related('course')
        grades = [
            {
                'course': g.course.title,
                'grade': g.letter_grade,
                'score': g.percentage,
            }
            for g in grades_qs
        ]

        try:
            profile = student.student_profile
            attendance_rate = float(profile.attendance_rate)
            gpa = float(profile.gpa) if profile.gpa else 0.0
        except StudentProfile.DoesNotExist:
            attendance_rate = 0.0
            gpa = 0.0

        try:
            service = GenAIService(provider_name=provider)
            summary = service.generate_report_card_summary(
                student_name=student.get_full_name(),
                grades=grades,
                attendance_rate=attendance_rate,
                gpa=gpa,
            )
            return Response({
                'success': True,
                'data': {
                    'provider': provider,
                    'student_id': student_id,
                    'student_name': student.get_full_name(),
                    'summary': summary,
                },
            })
        except ValueError as e:
            return Response(
                {'success': False, 'message': str(e)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception as e:
            return Response(
                {'success': False, 'message': f'Generation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class GenerateStudyRecommendationsView(GenericAPIView):
    """Generate AI-powered personalized study recommendations."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = StudyRecommendationRequestSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        student_id = serializer.validated_data['student_id']
        provider = serializer.validated_data.get('provider', 'openai')

        try:
            student = User.objects.get(pk=student_id, role='student')
        except User.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Student not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        from courses.models import Grade
        from profiles.models import StudentProfile

        weak_grades = Grade.objects.filter(
            student=student, score__lt=70,
        ).select_related('course')

        weak_subjects = [
            {
                'subject': g.course.title,
                'score': float(g.percentage),
                'topics': g.title,
            }
            for g in weak_grades
        ]

        try:
            profile = student.student_profile
            learning_style = profile.get_learning_preference_display() or 'General'
        except StudentProfile.DoesNotExist:
            learning_style = 'General'

        try:
            service = GenAIService(provider_name=provider)
            recommendations = service.generate_study_recommendations(
                student_name=student.get_full_name(),
                weak_subjects=weak_subjects,
                learning_style=learning_style,
            )
            return Response({
                'success': True,
                'data': {
                    'provider': provider,
                    'student_id': student_id,
                    'student_name': student.get_full_name(),
                    'recommendations': recommendations,
                },
            })
        except ValueError as e:
            return Response(
                {'success': False, 'message': str(e)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception as e:
            return Response(
                {'success': False, 'message': f'Generation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class GenericGenerateView(GenericAPIView):
    """Generic text generation endpoint (admin only)."""
    permission_classes = [IsAdmin]
    serializer_class = GenericGenerationSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            service = GenAIService(provider_name=serializer.validated_data['provider'])
            result = service.generate(
                prompt=serializer.validated_data['prompt'],
                system_prompt=serializer.validated_data.get('system_prompt') or None,
                max_tokens=serializer.validated_data['max_tokens'],
                temperature=serializer.validated_data['temperature'],
            )
            return Response({
                'success': True,
                'data': {
                    'provider': serializer.validated_data['provider'],
                    'content': result,
                },
            })
        except ValueError as e:
            return Response(
                {'success': False, 'message': str(e)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception as e:
            return Response(
                {'success': False, 'message': f'Generation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
