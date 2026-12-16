"""Contact notifications using server-only provider credentials."""
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler

from django.conf import settings
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.core.exceptions import ValidationError


class DeliveryError(Exception):
    """A configured provider did not accept the message."""


class NoRedirect(HTTPRedirectHandler):
    # Do not allow credentials to follow an HTTP redirect.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def configured():
    try:
        validate_email(settings.CONTACT_RECIPIENT)
    except ValidationError:
        return False
    if settings.CONTACT_TRANSPORT == 'smtp':
        return bool(settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD)
    if settings.CONTACT_TRANSPORT == 'resend':
        return bool(settings.RESEND_API_KEY and settings.CONTACT_FROM_EMAIL)
    return False


def deliver(data):
    if not configured():
        raise DeliveryError('Contact email unavailable')
    body = (
        f"Name: {data['name']}\n"
        f"Email: {data['email']}\n"
        f"Subject: {data['subject']}\n\n"
        f"{data['message']}"
    )
    subject = 'New portfolio contact inquiry'
    recipient = settings.CONTACT_RECIPIENT
    if settings.CONTACT_TRANSPORT == 'smtp':
        mail = EmailMessage(
            subject, body, settings.EMAIL_HOST_USER, [recipient],
            reply_to=[data['email']],
        )
        if mail.send(fail_silently=False) != 1:
            raise DeliveryError('SMTP provider did not accept message')
    else:
        payload = {
            'from': settings.CONTACT_FROM_EMAIL,
            'to': [recipient],
            'subject': subject,
            'text': body,
            'reply_to': [data['email']],
        }
        request = Request(
            'https://api.resend.com/emails',
            data=json.dumps(payload).encode('utf-8'),
            headers={
                'Authorization': f'Bearer {settings.RESEND_API_KEY}',
                'Content-Type': 'application/json',
                'User-Agent': 'JainamPortfolio/1.0',
            },
            method='POST',
        )
        with build_opener(NoRedirect()).open(request, timeout=settings.EMAIL_TIMEOUT) as response:
            result = json.loads(response.read(16_384))
            if not result.get('id'):
                raise DeliveryError('Email API did not acknowledge message')
