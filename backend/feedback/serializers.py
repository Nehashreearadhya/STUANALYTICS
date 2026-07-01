from rest_framework import serializers
from .models import Feedback, Survey, SurveyQuestion, SurveyResponse, QuestionResponse


class FeedbackSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)

    class Meta:
        model = Feedback
        fields = (
            'id', 'student', 'student_name', 'course', 'course_title',
            'teacher', 'teacher_name', 'rating', 'comment', 'sentiment',
            'sentiment_score', 'is_anonymous', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'sentiment', 'sentiment_score', 'created_at', 'updated_at')


class FeedbackCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ('course', 'teacher', 'rating', 'comment', 'is_anonymous')

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('Rating must be between 1 and 5.')
        return value

    def validate(self, attrs):
        student = self.context['request'].user
        course = attrs['course']
        if Feedback.objects.filter(student=student, course=course).exists():
            raise serializers.ValidationError('You have already submitted feedback for this course.')
        return attrs


class QuestionResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionResponse
        fields = ('question', 'text_answer', 'rating_answer', 'choice_answer', 'boolean_answer')


class SurveyQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SurveyQuestion
        fields = ('id', 'question_text', 'question_type', 'choices', 'is_required', 'order')
        read_only_fields = ('id',)


class SurveyResponseSerializer(serializers.ModelSerializer):
    answers = QuestionResponseSerializer(many=True, read_only=True)

    class Meta:
        model = SurveyResponse
        fields = ('id', 'survey', 'student', 'submitted_at', 'answers')
        read_only_fields = ('id', 'student', 'submitted_at')


class SurveySerializer(serializers.ModelSerializer):
    questions = SurveyQuestionSerializer(many=True, read_only=True)
    response_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Survey
        fields = (
            'id', 'title', 'description', 'course', 'created_by',
            'is_active', 'start_date', 'end_date', 'questions',
            'response_count', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')


class SurveyCreateSerializer(serializers.ModelSerializer):
    questions = SurveyQuestionSerializer(many=True, write_only=True)

    class Meta:
        model = Survey
        fields = ('title', 'description', 'course', 'is_active', 'start_date', 'end_date', 'questions')

    def create(self, validated_data):
        questions_data = validated_data.pop('questions', [])
        survey = Survey.objects.create(**validated_data)
        for i, q_data in enumerate(questions_data):
            SurveyQuestion.objects.create(survey=survey, order=i, **q_data)
        return survey


class SurveySubmitSerializer(serializers.Serializer):
    """Serializer for submitting survey responses."""
    answers = serializers.ListField(
        child=serializers.DictField(),
    )

    def validate_answers(self, value):
        for answer in value:
            if 'question_id' not in answer:
                raise serializers.ValidationError('Each answer must include question_id.')
        return value
