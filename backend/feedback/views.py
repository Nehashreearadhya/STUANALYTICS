from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q

from .models import Feedback, Survey, SurveyQuestion, SurveyResponse, QuestionResponse
from .serializers import (
    FeedbackSerializer,
    FeedbackCreateSerializer,
    SurveySerializer,
    SurveyCreateSerializer,
    SurveySubmitSerializer,
    SurveyResponseSerializer,
)
from .sentiment import SentimentAnalyzer
from accounts.permissions import IsAdmin, IsTeacherOrAbove, IsStudent

User = get_user_model()


MOCK_FEEDBACK_DATA = [
    {
        'id': 0,
        'student_name': 'Sample Student A',
        'course_title': 'Introduction to Computer Science',
        'teacher_name': 'Prof. Sharma',
        'rating': 5,
        'comment': 'Excellent course content and presentation architecture.',
        'sentiment': 'positive',
        'sentiment_score': 0.89,
        'is_anonymous': False,
    },
    {
        'id': 0,
        'student_name': 'Sample Student B',
        'course_title': 'Data Science Foundations',
        'teacher_name': 'Prof. Sharma',
        'rating': 4,
        'comment': 'The assignments were challenging but highly educational.',
        'sentiment': 'positive',
        'sentiment_score': 0.78,
        'is_anonymous': False,
    },
    {
        'id': 0,
        'student_name': 'Sample Student C',
        'course_title': 'Machine Learning Fundamentals',
        'teacher_name': 'Prof. Sharma',
        'rating': 3,
        'comment': 'Good teaching pace, found the practical labs highly interactive.',
        'sentiment': 'neutral',
        'sentiment_score': 0.52,
        'is_anonymous': False,
    },
    {
        'id': 0,
        'student_name': 'Sample Student D',
        'course_title': 'Discrete Mathematics',
        'teacher_name': 'Prof. Sharma',
        'rating': 2,
        'comment': 'Needs slightly more coverage on database optimization topics.',
        'sentiment': 'negative',
        'sentiment_score': 0.28,
        'is_anonymous': True,
    },
    {
        'id': 0,
        'student_name': 'Sample Student E',
        'course_title': 'Introduction to Computer Science',
        'teacher_name': 'Prof. Sharma',
        'rating': 4,
        'comment': 'Well structured curriculum with helpful real-world examples.',
        'sentiment': 'positive',
        'sentiment_score': 0.82,
        'is_anonymous': False,
    },
]


class FeedbackViewSet(viewsets.ModelViewSet):
    """Feedback and rating management viewset."""
    queryset = Feedback.objects.select_related('student', 'course', 'teacher').all()
    filterset_fields = ['course', 'teacher', 'rating', 'sentiment']
    ordering_fields = ['rating', 'created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return FeedbackCreateSerializer
        return FeedbackSerializer

    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [IsAuthenticated]
        elif self.action in ('update', 'partial_update', 'destroy'):
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'student':
            # Students can see their own feedback and anonymous feedback
            return qs.filter(student=self.request.user) | qs.filter(is_anonymous=True)
        elif self.request.user.role == 'teacher':
            return qs.filter(teacher=self.request.user)
        return qs

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())
        if not qs.exists():
            # Return mock feedback data with sentiment strings so charts aren't empty
            return Response({'success': True, 'data': MOCK_FEEDBACK_DATA, 'mock': True})
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        # Run sentiment analysis on the comment
        comment = serializer.validated_data.get('comment', '')
        sentiment_result = SentimentAnalyzer.analyze(comment)

        feedback = Feedback.objects.create(
            student=request.user,
            course=serializer.validated_data['course'],
            teacher=serializer.validated_data['teacher'],
            rating=serializer.validated_data['rating'],
            comment=comment,
            is_anonymous=serializer.validated_data.get('is_anonymous', False),
            sentiment=sentiment_result['sentiment'],
            sentiment_score=sentiment_result['score'],
        )

        return Response(
            {
                'success': True,
                'data': FeedbackSerializer(feedback).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['get'], url_path='teacher-summary')
    def teacher_summary(self, request):
        """Get aggregate feedback summary for a teacher."""
        teacher_id = request.query_params.get('teacher_id', request.user.id)
        feedbacks = Feedback.objects.filter(teacher_id=teacher_id)

        summary = feedbacks.aggregate(
            avg_rating=Avg('rating'),
            total_reviews=Count('id'),
            positive_count=Count('id', filter=Q(sentiment='positive')),
            neutral_count=Count('id', filter=Q(sentiment='neutral')),
            negative_count=Count('id', filter=Q(sentiment='negative')),
        )

        return Response({'success': True, 'data': summary})

    @action(detail=False, methods=['get'], url_path='course-summary')
    def course_summary(self, request):
        """Get aggregate feedback summary for a course."""
        course_id = request.query_params.get('course_id')
        if not course_id:
            return Response(
                {'success': False, 'message': 'course_id parameter is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        feedbacks = Feedback.objects.filter(course_id=course_id)
        summary = feedbacks.aggregate(
            avg_rating=Avg('rating'),
            total_reviews=Count('id'),
            positive_count=Count('id', filter=Q(sentiment='positive')),
            neutral_count=Count('id', filter=Q(sentiment='neutral')),
            negative_count=Count('id', filter=Q(sentiment='negative')),
        )

        return Response({'success': True, 'data': summary})


class SurveyViewSet(viewsets.ModelViewSet):
    """Survey management viewset."""
    queryset = Survey.objects.prefetch_related('questions').all()

    def get_serializer_class(self):
        if self.action == 'create':
            return SurveyCreateSerializer
        return SurveySerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            permission_classes = [IsTeacherOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'student':
            return qs.filter(is_active=True)
        return qs

    @action(detail=True, methods=['post'], url_path='submit')
    def submit_response(self, request, pk=None):
        """Submit a survey response as a student."""
        survey = self.get_object()

        if not survey.is_active:
            return Response(
                {'success': False, 'message': 'This survey is no longer active.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if SurveyResponse.objects.filter(survey=survey, student=request.user).exists():
            return Response(
                {'success': False, 'message': 'You have already submitted a response for this survey.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SurveySubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        survey_response = SurveyResponse.objects.create(
            survey=survey,
            student=request.user,
        )

        for answer_data in serializer.validated_data['answers']:
            try:
                question = SurveyQuestion.objects.get(
                    pk=answer_data['question_id'], survey=survey,
                )
                QuestionResponse.objects.create(
                    survey_response=survey_response,
                    question=question,
                    text_answer=answer_data.get('text_answer', ''),
                    rating_answer=answer_data.get('rating_answer'),
                    choice_answer=answer_data.get('choice_answer', ''),
                    boolean_answer=answer_data.get('boolean_answer'),
                )
            except SurveyQuestion.DoesNotExist:
                continue

        return Response(
            {'success': True, 'message': 'Survey response submitted successfully.'},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['get'], url_path='results')
    def results(self, request, pk=None):
        """Get aggregated survey results."""
        survey = self.get_object()
        responses = SurveyResponse.objects.filter(survey=survey)
        total_responses = responses.count()

        questions = survey.questions.all()
        results = []
        for question in questions:
            q_responses = QuestionResponse.objects.filter(question=question)
            result = {
                'question_id': question.id,
                'question_text': question.question_text,
                'question_type': question.question_type,
                'total_responses': q_responses.count(),
            }

            if question.question_type == 'rating':
                avg = q_responses.aggregate(avg=Avg('rating_answer'))['avg']
                result['average_rating'] = round(avg, 2) if avg else None
            elif question.question_type == 'multiple_choice':
                distribution = (
                    q_responses.values('choice_answer')
                    .annotate(count=Count('id'))
                    .order_by('-count')
                )
                result['distribution'] = list(distribution)
            elif question.question_type == 'yes_no':
                yes_count = q_responses.filter(boolean_answer=True).count()
                no_count = q_responses.filter(boolean_answer=False).count()
                result['yes_count'] = yes_count
                result['no_count'] = no_count

            results.append(result)

        return Response({
            'success': True,
            'data': {
                'survey_id': survey.id,
                'title': survey.title,
                'total_responses': total_responses,
                'questions': results,
            },
        })
