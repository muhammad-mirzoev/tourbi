from django.conf import settings
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Category, Service, Status

COOKIE_MAX_AGE = 365 * 24 * 60 * 60


def _is_valid_lang(code):
    return code in dict(settings.LANGUAGES)


def language_gate(request):
    code = request.COOKIES.get(settings.LANG_COOKIE)
    if code and _is_valid_lang(code):
        with translation.override(code):
            return redirect(reverse("home"))
    return render(request, "core/language_gate.html", {"languages": settings.LANGUAGES})


def set_language(request, code):
    if not _is_valid_lang(code):
        raise Http404
    next_url = request.GET.get("next", "")
    if not (next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()})):
        with translation.override(code):
            next_url = reverse("home")
    response = redirect(next_url)
    response.set_cookie(settings.LANG_COOKIE, code, max_age=COOKIE_MAX_AGE, samesite="Lax")
    return response


def home(request):
    """Главная: поиск и сетка популярных сервисов (is_featured)."""
    featured = Service.objects.published().filter(is_featured=True).select_related("category")[:10]
    return render(request, "core/home.html", {"featured": featured})


def services(request):
    """Каталог сервисов: фильтр по категории (?cat=) и поиск (?q=)."""
    q = request.GET.get("q", "").strip()[:100]
    cat = request.GET.get("cat", "")

    qs = Service.objects.published().select_related("category")
    if cat:
        qs = qs.filter(category__slug=cat)
    items = list(qs)
    if q:
        needle = q.casefold()
        items = [s for s in items if needle in s.search_blob]

    categories = Category.objects.filter(
        kind=Category.Kind.SERVICE, is_active=True, services__status=Status.PUBLISHED
    ).distinct()

    return render(request, "core/services.html", {
        "services": items, "categories": categories, "q": q, "current_cat": cat,
    })


def service_detail(request, slug):
    """Карточка сервиса со ссылками на сайт и магазины приложений."""
    service = get_object_or_404(Service.objects.published().select_related("category"), slug=slug)
    similar = service.similar.published()
    return render(request, "core/service_detail.html", {"service": service, "similar": similar})


def _stub(title_key):
    def view(request):
        return render(request, "core/stub.html", {"title_key": title_key})
    return view


routes = _stub("nav.routes")
profile = _stub("nav.profile")