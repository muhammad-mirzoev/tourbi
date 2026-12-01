from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Article, Category, Place, Service, Status

admin.site.site_header = "BishTour - управление контентом"
admin.site.site_title = "BishTour"
admin.site.index_title = "Контент"


class PublishActionsMixin:
    """Кнопки «Опубликовать / В черновик» для выбранных записей (с проверкой правил)."""
    actions = ["make_published", "make_draft"]

    @admin.action(description="Опубликовать выбранные (с проверкой)")
    def make_published(self, request, queryset):
        done = 0
        for obj in queryset:
            obj.status = Status.PUBLISHED
            try:
                obj.full_clean()
            except ValidationError as e:
                self.message_user(request, f"«{obj}» не опубликован: {'; '.join(e.messages)}",
                                  messages.WARNING)
                continue
            obj.save(update_fields=["status", "updated_at"])
            done += 1
        self.message_user(request, f"Опубликовано: {done}")

    @admin.action(description="Вернуть в черновик")
    def make_draft(self, request, queryset):
        n = queryset.update(status=Status.DRAFT)
        self.message_user(request, f"Возвращено в черновик: {n}")

    def save_model(self, request, obj, form, change):
        # запоминаем, кто изменил дату проверки
        if "last_verified_at" in form.changed_data:
            obj.verified_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name_ru", "kind", "icon", "sort_order", "is_active")
    list_filter = ("kind", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("name_ru", "name_en", "slug")
    prepopulated_fields = {"slug": ("name_en",)}


@admin.register(Service)
class ServiceAdmin(PublishActionsMixin, admin.ModelAdmin):
    list_display = ("name", "category", "status", "is_featured", "has_links",
                    "last_verified_at", "sort_order")
    list_filter = ("status", "category", "is_featured")
    list_editable = ("is_featured", "sort_order")
    search_fields = ("name", "short_ru", "short_en", "slug")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("similar",)
    readonly_fields = ("verified_by",)
    fieldsets = (
        ("Основное", {"fields": ("name", "slug", "category", "status", "is_featured", "sort_order")}),
        ("Плитка-значок", {"fields": ("logo", "icon_letter", "icon_color")}),
        ("Описание: RU и EN (обязательно)", {"fields": ("short_ru", "short_en", "description_ru", "description_en")}),
        ("Переводы: 中文 и Кыргызча", {"classes": ("collapse",),
                                      "fields": ("short_zh", "description_zh", "short_ky", "description_ky")}),
        ("Официальные ссылки", {"fields": ("website_url", "google_play_url", "app_store_url")}),
        ("Связи", {"fields": ("similar",)}),
        ("Проверка данных", {"fields": ("source_name", "source_url", "last_verified_at", "verified_by")}),
    )

    @admin.display(boolean=True, description="Ссылки")
    def has_links(self, obj):
        return obj.has_links


@admin.register(Place)
class PlaceAdmin(PublishActionsMixin, admin.ModelAdmin):
    list_display = ("name_ru", "category", "difficulty", "status", "is_featured", "last_verified_at")
    list_filter = ("status", "category", "difficulty", "is_featured")
    list_editable = ("is_featured",)
    search_fields = ("name_ru", "name_en", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
    readonly_fields = ("verified_by",)
    fieldsets = (
        ("Основное", {"fields": ("slug", "category", "status", "is_featured", "sort_order", "cover")}),
        ("Тексты: RU и EN (обязательно)", {"fields": ("name_ru", "name_en", "summary_ru", "summary_en",
                                                      "description_ru", "description_en")}),
        ("Переводы: 中文 и Кыргызча", {"classes": ("collapse",),
                                      "fields": ("name_zh", "summary_zh", "description_zh",
                                                 "name_ky", "summary_ky", "description_ky")}),
        ("Местоположение", {"fields": ("lat", "lng")}),
        ("Маршрут", {"fields": ("difficulty", "duration_days_min", "duration_days_max")}),
        ("Контакты", {"fields": ("phone", "website_url", "hours_text")}),
        ("Проверка данных", {"fields": ("source_name", "source_url", "last_verified_at", "verified_by")}),
    )


@admin.register(Article)
class ArticleAdmin(PublishActionsMixin, admin.ModelAdmin):
    list_display = ("title_ru", "kind", "status", "last_verified_at", "sort_order")
    list_filter = ("status", "kind")
    search_fields = ("title_ru", "title_en", "slug")
    prepopulated_fields = {"slug": ("title_en",)}
    readonly_fields = ("verified_by",)
    fieldsets = (
        ("Основное", {"fields": ("slug", "kind", "status", "sort_order")}),
        ("Тексты: RU и EN (обязательно)", {"fields": ("title_ru", "title_en", "body_ru", "body_en")}),
        ("Переводы: 中文 и Кыргызча", {"classes": ("collapse",),
                                      "fields": ("title_zh", "body_zh", "title_ky", "body_ky")}),
        ("Проверка данных", {"fields": ("source_name", "source_url", "last_verified_at", "verified_by")}),
    )