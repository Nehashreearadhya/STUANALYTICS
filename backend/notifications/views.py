from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model

from .models import Notification
from .serializers import (
    NotificationSerializer,
    NotificationCreateSerializer,
    BulkNotificationSerializer,
)
from .services import NotificationService
from .tasks import send_notification_task, send_bulk_notifications_task
from accounts.permissions import IsAdmin, IsTeacherOrAbove

User = get_user_model()


class NotificationViewSet(viewsets.ModelViewSet):
    """Notification management viewset."""
    queryset = Notification.objects.select_related('recipient').all()
    serializer_class = NotificationSerializer
    filterset_fields = ['channel', 'priority', 'status', 'is_read', 'recipient']
    ordering_fields = ['created_at', 'priority']

    def get_permissions(self):
        if self.action in ('create', 'bulk_create'):
            permission_classes = [IsTeacherOrAbove]
        elif self.action == 'destroy':
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [perm() for perm in permission_classes]

    def get_queryset(self):
        if self.request.user.role == 'admin' or self.request.user.is_superuser:
            return super().get_queryset()
        return super().get_queryset().filter(recipient=self.request.user)

    @action(detail=False, methods=['get'], url_path='unread')
    def unread(self, request):
        """Get unread notifications for the authenticated user."""
        notifications = self.get_queryset().filter(is_read=False)
        serializer = self.get_serializer(notifications, many=True)
        return Response({'success': True, 'data': serializer.data})

    @action(detail=False, methods=['post'], url_path='mark-all-read')
    def mark_all_read(self, request):
        """Mark all notifications as read for the authenticated user."""
        updated = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response(
            {'success': True, 'message': f'{updated} notifications marked as read.'},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=['post'], url_path='mark-read')
    def mark_read(self, request, pk=None):
        """Mark a single notification as read."""
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=['is_read'])
        return Response({'success': True, 'message': 'Notification marked as read.'})

    def create(self, request, *args, **kwargs):
        """Create and dispatch a notification."""
        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            recipient = User.objects.get(pk=serializer.validated_data['recipient_id'])  # type: ignore[index]
        except User.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Recipient not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        results = NotificationService.send_multi_channel(
            recipient=recipient,
            title=serializer.validated_data['title'],  # type: ignore[index]
            message=serializer.validated_data['message'],  # type: ignore[index]
            channels=serializer.validated_data['channels'],  # type: ignore[index]
            priority=serializer.validated_data['priority'],  # type: ignore[index]
            data=serializer.validated_data.get('data', {}),  # type: ignore[union-attr]
        )

        return Response(
            {'success': True, 'data': results},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['post'], url_path='bulk')
    def bulk_create(self, request):
        """Send bulk notifications to multiple recipients via Celery."""
        serializer = BulkNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        recipient_ids = serializer.validated_data['recipient_ids']  # type: ignore[index]
        channels = serializer.validated_data['channels']  # type: ignore[index]
        title = serializer.validated_data['title']  # type: ignore[index]
        message = serializer.validated_data['message']  # type: ignore[index]
        priority = serializer.validated_data['priority']  # type: ignore[index]
        data = serializer.validated_data.get('data', {})  # type: ignore[union-attr]

        notification_ids = []
        for rid in recipient_ids:
            try:
                recipient = User.objects.get(pk=rid)
                for channel in channels:
                    notification = Notification.objects.create(
                        recipient=recipient,
                        channel=channel,
                        priority=priority,
                        title=title,
                        message=message,
                        data=data,
                    )
                    notification_ids.append(notification.id)
            except User.DoesNotExist:
                continue

        # Dispatch via Celery
        send_bulk_notifications_task.delay(notification_ids)  # type: ignore[operator]

        return Response(
            {'success': True, 'message': f'{len(notification_ids)} notifications queued for delivery.'},
            status=status.HTTP_202_ACCEPTED,
        )
