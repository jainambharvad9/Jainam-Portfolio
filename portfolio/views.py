import hashlib
import logging

from django.conf import settings
from django.core.cache import cache
from django.shortcuts import render
from django.views.decorators.http import require_http_methods, require_safe
from django.views.decorators.csrf import csrf_protect

from .contact_mail import configured, deliver
from .forms import ContactForm

logger = logging.getLogger(__name__)


@require_safe
def index(request):
    # The portfolio is curated in the template; no database query is needed.
    return render(request, 'index.html')


@require_safe
def resume(request):
    return render(request, 'resume.html')


@require_safe
def profile(request):
    return render(request, 'profile.html')


@csrf_protect
@require_http_methods(['GET', 'HEAD', 'POST'])
def contact(request):
    ready = configured()
    form = ContactForm(request.POST if request.method == 'POST' else None)
    context = {'form': form, 'contact_ready': ready,
               'contact_email': settings.CONTACT_RECIPIENT if ready else 'jainambharvad9@gmail.com'}
    status = 200
    if request.method == 'POST':
        if not ready:
            context['delivery_error'] = 'The contact form is unavailable. Please use email or LinkedIn.'
            status = 503
        elif not form.is_valid():
            status = 400
        else:
            # Process-local burst and global limits; these are a lightweight
            # abuse guard, not a distributed rate limiter.
            remote = request.META.get('REMOTE_ADDR', 'unknown')
            key = 'contact:' + hashlib.sha256(remote.encode()).hexdigest()
            cache.add(key, 0, 60)
            cache.add('contact:global', 0, 60)
            try:
                attempt = cache.incr(key)
                total = cache.incr('contact:global')
            except ValueError:
                attempt, total = 99, 99
            if attempt > 3 or total > 20:
                context['delivery_error'] = 'Too many submissions. Please wait a minute and try again.'
                status = 429
            else:
                try:
                    deliver(form.cleaned_data)
                except Exception:
                    # No credential, visitor content or raw provider error is logged.
                    logger.warning('Portfolio contact delivery failed (%s)', settings.CONTACT_TRANSPORT)
                    context['delivery_error'] = 'Your message could not be sent. Please try again or use the email link.'
                    status = 503
                else:
                    context['sent'] = True
                    context['form'] = ContactForm()
    return render(request, 'contact.html', context, status=status)
