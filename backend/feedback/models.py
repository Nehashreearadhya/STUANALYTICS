from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Feedback(models.Model):
    """End-of-course feedback and rating from students."""

    class Sentiment(models.TextChoices):
        POSITIVE = 'positive', 'Positive'
        NEUTRAL = 'neutral', 'Neutral'
        NEGATIVE = 'negative', 'Negative'

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='given_feedback',
    )
    course = models.ForeignKey(
        'courses.Course', on_delete=models.CASCADE, related_name='feedback',
    )
    teacher = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='received_feedback',
    )
    rating = models.PositiveSmallIntegerField(
        help_text='Rating from 1 to 5 stars',
    )
    comment = models.TextField(blank=True, default='')
    sentiment = models.CharField(
        max_length=10, choices=Sentiment.choices, blank=True, default='',
    )
    sentiment_score = models.FloatField(null=True, blank=True)
    is_anonymous = models.BooleanField(default=False)  # type: ignore[arg-type]
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'feedback'
        unique_together = ('student', 'course')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.get_full_name()} -> {self.course.code}: {self.rating}/5"

    def clean(self):
        from django.core.exceptions import ValidationError
        if not 1 <= self.rating <= 5:
            raise ValidationError({'rating': 'Rating must be between 1 and 5.'})


class Survey(models.Model):
    """Survey model for collecting structured feedback."""

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    course = models.ForeignKey(
        'courses.Course', on_delete=models.CASCADE, related_name='surveys',
        null=True, blank=True,
    )
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='surveys_created',
    )
    is_active = models.BooleanField(default=True)  # type: ignore[arg-type]
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'surveys'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class SurveyQuestion(models.Model):
    """Individual questions within a survey."""

    class QuestionType(models.TextChoices):
        TEXT = 'text', 'Text'
        RATING = 'rating', 'Rating (1-5)'
        MULTIPLE_CHOICE = 'multiple_choice', 'Multiple Choice'
        YES_NO = 'yes_no', 'Yes/No'

    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QuestionType.choices)
    choices = models.JSONField(
        default=list, blank=True,
        help_text='List of choices for multiple_choice type, e.g. ["Good", "Average", "Poor"]',
    )
    is_required = models.BooleanField(default=True)  # type: ignore[arg-type]
    order = models.PositiveIntegerField(default=0)  # type: ignore[arg-type]

    class Meta:
        db_table = 'survey_questions'
        ordering = ['order']

    def __str__(self):
        return f"{self.survey.title} - Q{self.order}: {self.question_text[:50]}"  # type: ignore[index]


class SurveyResponse(models.Model):
    """Individual response to a survey from a student."""

    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='responses')
    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='survey_responses',
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'survey_responses'
        unique_together = ('survey', 'student')

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.survey.title}"


class QuestionResponse(models.Model):
    """Response to an individual survey question."""

    survey_response = models.ForeignKey(
        SurveyResponse, on_delete=models.CASCADE, related_name='answers',
    )
    question = models.ForeignKey(
        SurveyQuestion, on_delete=models.CASCADE, related_name='responses',
    )
    text_answer = models.TextField(blank=True, default='')
    rating_answer = models.PositiveSmallIntegerField(null=True, blank=True)
    choice_answer = models.CharField(max_length=255, blank=True, default='')
    boolean_answer = models.BooleanField(null=True, blank=True)

    class Meta:
        db_table = 'question_responses'
        unique_together = ('survey_response', 'question')

    def __str__(self):
        return f"Answer to: {self.question.question_text[:50]}"
