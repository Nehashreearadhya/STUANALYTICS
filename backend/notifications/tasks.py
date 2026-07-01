from celery import shared_task
from .services import NotificationService
from .models import Notification


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_notification_task(self, notification_id):
    """Async task to send a single notification."""
    try:
        notification = Notification.objects.get(pk=notification_id)
        NotificationService.send_notification(notification)
    except Notification.DoesNotExist:
        pass
    except Exception as exc:
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_bulk_notifications_task(self, notification_ids):
    """Async task to send multiple notifications."""
    for nid in notification_ids:
        try:
            notification = Notification.objects.get(pk=nid)
            NotificationService.send_notification(notification)
        except Notification.DoesNotExist:
            continue
        except Exception as exc:
            raise self.retry(exc=exc)


@shared_task
def check_low_attendance_alerts():
    """Periodic task to detect and notify students with low attendance."""
    from django.contrib.auth import get_user_model
    from profiles.models import StudentProfile
    from courses.models import Enrollment

    User = get_user_model()

    # Find students with attendance rate below 75%
    low_attendance_students = StudentProfile.objects.filter(
        attendance_rate__lt=75.00,
    ).select_related('user')

    for profile in low_attendance_students:
        NotificationService.send_multi_channel(
            recipient=profile.user,
            title='Low Attendance Alert',
            message=f'Your attendance rate is {profile.attendance_rate}%. Please improve your attendance to avoid academic consequences.',
            channels=[Notification.Channel.EMAIL, Notification.Channel.IN_APP],
            priority=Notification.Priority.HIGH,
            data={'attendance_rate': str(profile.attendance_rate)},
        )


@shared_task
def check_upcoming_exams():
    """Periodic task to notify students about upcoming exams."""
    # This would integrate with a course schedule / exam calendar model
    pass
