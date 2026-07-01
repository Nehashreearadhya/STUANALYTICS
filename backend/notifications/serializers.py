from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            'id', 'recipient', 'channel', 'priority', 'status',
            'title', 'message', 'data', 'is_read', 'sent_at',
            'read_at', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'status', 'sent_at', 'read_at', 'created_at', 'updated_at')


class NotificationCreateSerializer(serializers.Serializer):
    """Serializer for creating notifications (admin/teacher only)."""
    recipient_id = serializers.IntegerField()
    channels = serializers.ListField(
        child=serializers.ChoiceField(choices=Notification.Channel.choices),
    )
    priority = serializers.ChoiceField(choices=Notification.Priority.choices, default='medium')
    title = serializers.CharField(max_length=255)
    message = serializers.CharField()
    data = serializers.JSONField(required=False, default=dict)  # type: ignore[assignment]


class BulkNotificationSerializer(serializers.Serializer):
    """Serializer for sending notifications to multiple recipients."""
    recipient_ids = serializers.ListField(child=serializers.IntegerField())
    channels = serializers.ListField(
        child=serializers.ChoiceField(choices=Notification.Channel.choices),
    )
    priority = serializers.ChoiceField(choices=Notification.Priority.choices, default='medium')
    title = serializers.CharField(max_length=255)
    message = serializers.CharField()
    data = serializers.JSONField(required=False, default=dict)  # type: ignore[assignment]
