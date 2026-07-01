import logging
import requests
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from twilio.rest import Client

logger = logging.getLogger(__name__)


class NotificationService:
    """Unified notification service handling Email, SMS, and WhatsApp channels."""

    @staticmethod
    def send_email(recipient_email, subject, context, template_name='notifications/default_email.html'):
        """Send an HTML email notification."""
        try:
            html_message = render_to_string(template_name, context)
            plain_message = context.get('message', '')
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=False,
            )
            logger.info(f"Email sent to {recipient_email}: {subject}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email to {recipient_email}: {e}")
            return False

    @staticmethod
    def send_sms(phone_number, message):
        """Send an SMS notification via Twilio."""
        if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_PHONE_NUMBER]):
            logger.warning("Twilio credentials not configured. SMS not sent.")
            return False

        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            message_obj = client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone_number,
            )
            logger.info(f"SMS sent to {phone_number}: {message_obj.sid}")
            return True
        except Exception as e:
            logger.error(f"Failed to send SMS to {phone_number}: {e}")
            return False

    @staticmethod
    def send_whatsapp(phone_number, template_name='hello_world', template_parameters=None):
        """Send a WhatsApp message via WhatsApp Business API."""
        if not all([settings.WHATSAPP_ACCESS_TOKEN, settings.WHATSAPP_PHONE_NUMBER_ID]):
            logger.warning("WhatsApp credentials not configured. Message not sent.")
            return False

        try:
            url = f"{settings.WHATSAPP_API_URL}/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
            headers = {
                'Authorization': f'Bearer {settings.WHATSAPP_ACCESS_TOKEN}',
                'Content-Type': 'application/json',
            }
            payload = {
                'messaging_product': 'whatsapp',
                'to': phone_number,
                'type': 'template',
                'template': {
                    'name': template_name,
                    'language': {'code': 'en'},
                },
            }
            if template_parameters:
                payload['template']['components'] = template_parameters

            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            logger.info(f"WhatsApp message sent to {phone_number}")
            return True
        except Exception as e:
            logger.error(f"Failed to send WhatsApp message to {phone_number}: {e}")
            return False

    @classmethod
    def send_notification(cls, notification):
        """Route and dispatch a notification through its designated channel."""
        from .models import Notification

        user = notification.recipient
        success = False

        if notification.channel == Notification.Channel.EMAIL:
            success = cls.send_email(
                recipient_email=user.email,
                subject=notification.title,
                context={
                    'user': user,
                    'title': notification.title,
                    'message': notification.message,
                    'data': notification.data,
                },
            )
        elif notification.channel == Notification.Channel.SMS:
            phone = user.phone_number
            if phone:
                success = cls.send_sms(phone, notification.message)
            else:
                logger.warning(f"No phone number for user {user.id}. SMS not sent.")

        elif notification.channel == Notification.Channel.WHATSAPP:
            phone = user.phone_number
            if phone:
                success = cls.send_whatsapp(phone)
            else:
                logger.warning(f"No phone number for user {user.id}. WhatsApp not sent.")

        elif notification.channel == Notification.Channel.IN_APP:
            # In-app notifications are just stored in the DB
            success = True

        if success:
            notification.status = Notification.Status.SENT
        else:
            notification.status = Notification.Status.FAILED
        notification.save(update_fields=['status'])

        return success

    @classmethod
    def send_multi_channel(cls, recipient, title, message, channels, data=None, priority='medium'):
        """Send a notification through multiple channels."""
        from .models import Notification

        results = {}
        for channel in channels:
            notification = Notification.objects.create(
                recipient=recipient,
                channel=channel,
                priority=priority,
                title=title,
                message=message,
                data=data or {},
            )
            results[channel] = cls.send_notification(notification)

        return results
