from django.shortcuts import render
from django.views.decorators.http import require_safe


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


@require_safe
def contact(request):
    # Contact links use email/LinkedIn directly; never claim an unsent message
    # was received by the portfolio owner.
    return render(request, 'contact.html')
