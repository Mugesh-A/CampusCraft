"""Context processors for CampusCraft."""
from django.conf import settings


def firebase_config(request):
    """Make Firebase configuration available in all templates."""
    return {
        'FIREBASE_CONFIG': settings.FIREBASE_CONFIG,
        'ALLOWED_EMAIL_DOMAIN': settings.ALLOWED_EMAIL_DOMAIN,
    }

