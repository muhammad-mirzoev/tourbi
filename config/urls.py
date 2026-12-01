from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from django.conf import settings
from django.conf.urls.static import static

from core import views as core_views

urlpatterns = [
    path("", core_views.language_gate, name="language_gate"),
    path("lang/<str:code>/", core_views.set_language, name="set_language"),
    path("admin/", admin.site.urls),
]

# Всё остальное живёт под префиксом языка: /ru/..., /en/..., /zh-hans/..., /ky/...
urlpatterns += i18n_patterns(
    path("", include("core.urls")),
    prefix_default_language=True,
)

if settings.DEBUG:
    # в режиме разработки Django сам отдаёт загруженные файлы
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)