from rest_framework import serializers


class ReportCardRequestSerializer(serializers.Serializer):
    """Serializer for report card summary generation."""
    student_id = serializers.IntegerField()
    provider = serializers.ChoiceField(
        choices=['openai', 'anthropic'],
        default='openai',
        required=False,
    )


class StudyRecommendationRequestSerializer(serializers.Serializer):
    """Serializer for study recommendation generation."""
    student_id = serializers.IntegerField()
    provider = serializers.ChoiceField(
        choices=['openai', 'anthropic'],
        default='openai',
        required=False,
    )


class GenericGenerationSerializer(serializers.Serializer):
    """Serializer for generic text generation."""
    prompt = serializers.CharField()
    system_prompt = serializers.CharField(required=False, default='')
    provider = serializers.ChoiceField(
        choices=['openai', 'anthropic'],
        default='openai',
        required=False,
    )
    max_tokens = serializers.IntegerField(default=1000, min_value=1, max_value=4000)
    temperature = serializers.FloatField(default=0.7, min_value=0.0, max_value=2.0)


class GenerationResultSerializer(serializers.Serializer):
    """Serializer for generation results."""
    provider = serializers.CharField()
    content = serializers.CharField()
