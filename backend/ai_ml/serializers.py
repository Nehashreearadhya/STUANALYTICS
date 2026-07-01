from rest_framework import serializers


class StudentRiskPredictionSerializer(serializers.Serializer):
    """Serializer for student risk prediction input."""
    student_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        help_text='List of student IDs to predict. If empty, predicts for all students.',
    )


class RiskPredictionResultSerializer(serializers.Serializer):
    """Serializer for risk prediction output."""
    student_id = serializers.IntegerField()
    risk_level = serializers.CharField()
    confidence = serializers.FloatField()
    risk_probability = serializers.DictField()


class EnrollmentPredictionInputSerializer(serializers.Serializer):
    """Serializer for enrollment prediction input."""
    course_codes = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        help_text='List of course codes to predict. If empty, predicts for all courses.',
    )
    months_ahead = serializers.IntegerField(
        default=3,
        min_value=1,
        max_value=12,
        help_text='Number of months ahead to predict.',
    )


class EnrollmentPredictionResultSerializer(serializers.Serializer):
    """Serializer for enrollment prediction output."""
    course_code = serializers.CharField()
    predicted_enrollment = serializers.IntegerField()
    month = serializers.IntegerField()
    year = serializers.IntegerField()


class ModelTrainingSerializer(serializers.Serializer):
    """Serializer for triggering model training."""
    model_type = serializers.ChoiceField(
        choices=['performance', 'enrollment', 'both'],
        default='both',
    )


class FeatureImportanceSerializer(serializers.Serializer):
    """Serializer for feature importance output."""
    feature = serializers.CharField()
    importance = serializers.FloatField()
