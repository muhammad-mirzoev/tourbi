from django.conf import settings


def site(request):
    """Делает SITE_NAME доступным во всех шаблонах."""
    return {"SITE_NAME": settings.SITE_NAME}