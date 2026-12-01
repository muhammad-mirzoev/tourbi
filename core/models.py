from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import get_language

from .i18n import LANG_SUFFIX

STALE_DAYS = 180  # через сколько дней данные считаются устаревшими [предложение, обсудить в команде]


# ───────────────────────── Общие "кирпичики" ─────────────────────────

class Status(models.TextChoices):
    DRAFT = "draft", "Черновик"
    PUBLISHED = "published", "Опубликовано"
    ARCHIVED = "archived", "В архиве"


class TranslatedMixin:
    """
    Достаёт текст на языке пользователя:
        self.tr("name") -> name_<язык>, если пусто, то name_en, потом name_ru
    """
    def tr(self, base):
        suffix = LANG_SUFFIX.get(get_language() or "ru", "ru")
        for s in (suffix, "en", "ru"):
            value = getattr(self, f"{base}_{s}", "")
            if value:
                return value
        return ""


class ContentQuerySet(models.QuerySet):
    def published(self):
        """Только то, что можно показывать туристам."""
        return self.filter(status=Status.PUBLISHED)


class ContentBase(models.Model):
    """
    Общие поля для всего, что проверяется и публикуется:
    статус, источник, дата проверки, кто проверил.
    """
    status = models.CharField("Статус", max_length=10, choices=Status.choices,
                              default=Status.DRAFT, db_index=True)
    source_name = models.CharField("Источник (название)", max_length=200, blank=True,
                                   help_text="Например: официальный сайт сервиса")
    source_url = models.URLField("Источник (ссылка)", blank=True)
    last_verified_at = models.DateField("Дата проверки", null=True, blank=True)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Проверил",
                                    null=True, blank=True, editable=False,
                                    on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ContentQuerySet.as_manager()

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        # правило ТЗ: опубликовать можно только проверенное, с источником
        if self.status == Status.PUBLISHED:
            errors = {}
            if not self.source_name:
                errors["source_name"] = "Для публикации укажите источник."
            if not self.last_verified_at:
                errors["last_verified_at"] = "Для публикации укажите дату проверки."
            if errors:
                raise ValidationError(errors)

    @property
    def is_stale(self):
        """True, если данные давно не проверялись (для пометки «устарело»)."""
        if not self.last_verified_at:
            return False
        return (timezone.localdate() - self.last_verified_at).days > STALE_DAYS


# ───────────────────────── Категории ─────────────────────────

class Category(TranslatedMixin, models.Model):
    """Категории для сервисов (Транспорт, Жильё…) и для мест (Горы, Озёра…)."""

    class Kind(models.TextChoices):
        SERVICE = "service", "Сервисы"
        PLACE = "place", "Места и маршруты"

    slug = models.SlugField("Код (латиницей)", max_length=64, unique=True)
    kind = models.CharField("Для чего", max_length=10, choices=Kind.choices)
    name_ru = models.CharField("Название (RU)", max_length=100)
    name_en = models.CharField("Название (EN)", max_length=100)
    name_zh = models.CharField("Название (中文)", max_length=100, blank=True)
    name_ky = models.CharField("Название (Кыргызча)", max_length=100, blank=True)
    icon = models.CharField("Значок (эмодзи)", max_length=8, blank=True)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=100)
    is_active = models.BooleanField("Показывать", default=True)

    class Meta:
        ordering = ["kind", "sort_order", "id"]
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    @property
    def name(self):
        return self.tr("name")

    def __str__(self):
        return f"{self.name_ru} ({self.get_kind_display()})"


# ───────────────────────── Сервисы (каталог приложений и сайтов) ─────────────────────────

class Service(TranslatedMixin, ContentBase):
    """
    Внешний сервис: 2ГИС, Yandex Go, Mega…
    Мы НЕ делаем свои копии, а храним описание и ссылки (сайт, Google Play, App Store).
    """
    slug = models.SlugField("Код (латиницей)", max_length=80, unique=True)
    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.PROTECT,
                                 limit_choices_to={"kind": "service"}, related_name="services")
    name = models.CharField("Название бренда", max_length=80)

    short_ru = models.CharField("Кратко (RU)", max_length=120)
    short_en = models.CharField("Кратко (EN)", max_length=120)
    short_zh = models.CharField("Кратко (中文)", max_length=120, blank=True)
    short_ky = models.CharField("Кратко (Кыргызча)", max_length=120, blank=True)

    description_ru = models.TextField("Описание (RU)", blank=True)
    description_en = models.TextField("Описание (EN)", blank=True)
    description_zh = models.TextField("Описание (中文)", blank=True)
    description_ky = models.TextField("Описание (Кыргызча)", blank=True)

    # Плитка-значок как в макете: логотип или цветной квадрат с буквой
    logo = models.ImageField("Логотип", upload_to="services/", blank=True)
    icon_letter = models.CharField("Буква на плитке", max_length=3, blank=True)
    icon_color = models.CharField(
        "Цвет плитки", max_length=7, default="#1e6fd9",
        validators=[RegexValidator(r"^#[0-9a-fA-F]{6}$", "Формат: #RRGGBB, например #2bb24c")],
        help_text="HEX, например #2bb24c")

    # Ссылки: только официальные
    website_url = models.URLField("Сайт", blank=True)
    google_play_url = models.URLField("Google Play", blank=True)
    app_store_url = models.URLField("App Store", blank=True)

    similar = models.ManyToManyField("self", verbose_name="Похожие сервисы", blank=True)
    is_featured = models.BooleanField("Показывать на главной", default=False)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=100)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Сервис"
        verbose_name_plural = "Сервисы"

    @property
    def short(self):
        return self.tr("short")

    @property
    def description(self):
        return self.tr("description")

    @property
    def has_links(self):
        return bool(self.website_url or self.google_play_url or self.app_store_url)

    @property
    def search_blob(self):
        """Все тексты сервиса в одну строку (для поиска на любом языке)."""
        parts = [self.name]
        for field in ("short", "description"):
            for lang in ("ru", "en", "zh", "ky"):
                parts.append(getattr(self, f"{field}_{lang}", ""))
        return " ".join(parts).casefold()

    def clean(self):
        super().clean()
        if self.status == Status.PUBLISHED and not self.has_links:
            raise ValidationError("Для публикации добавьте хотя бы одну ссылку (сайт, Google Play или App Store).")

    def __str__(self):
        return self.name


# ───────────────────────── Места и маршруты ─────────────────────────

class Place(TranslatedMixin, ContentBase):
    """Место или маршрут: озеро, каньон, ущелье, музей…"""

    class Difficulty(models.TextChoices):
        EASY = "easy", "Лёгкая"
        MEDIUM = "medium", "Средняя"
        HARD = "hard", "Сложная"

    slug = models.SlugField("Код (латиницей)", max_length=120, unique=True)
    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.PROTECT,
                                 limit_choices_to={"kind": "place"}, related_name="places")

    name_ru = models.CharField("Название (RU)", max_length=150)
    name_en = models.CharField("Название (EN)", max_length=150)
    name_zh = models.CharField("Название (中文)", max_length=150, blank=True)
    name_ky = models.CharField("Название (Кыргызча)", max_length=150, blank=True)

    summary_ru = models.CharField("Кратко (RU)", max_length=250)
    summary_en = models.CharField("Кратко (EN)", max_length=250)
    summary_zh = models.CharField("Кратко (中文)", max_length=250, blank=True)
    summary_ky = models.CharField("Кратко (Кыргызча)", max_length=250, blank=True)

    description_ru = models.TextField("Описание (RU)", blank=True)
    description_en = models.TextField("Описание (EN)", blank=True)
    description_zh = models.TextField("Описание (中文)", blank=True)
    description_ky = models.TextField("Описание (Кыргызча)", blank=True)

    cover = models.ImageField("Обложка", upload_to="places/", blank=True)

    # Координаты для карты (этап 5)
    lat = models.DecimalField("Широта", max_digits=9, decimal_places=6,
                              validators=[MinValueValidator(-90), MaxValueValidator(90)])
    lng = models.DecimalField("Долгота", max_digits=9, decimal_places=6,
                              validators=[MinValueValidator(-180), MaxValueValidator(180)])

    difficulty = models.CharField("Сложность", max_length=8, choices=Difficulty.choices, blank=True)
    duration_days_min = models.PositiveSmallIntegerField("Дней (от)", null=True, blank=True)
    duration_days_max = models.PositiveSmallIntegerField("Дней (до)", null=True, blank=True)

    phone = models.CharField("Телефон", max_length=40, blank=True)
    website_url = models.URLField("Сайт", blank=True)
    hours_text = models.CharField("Время работы", max_length=300, blank=True)

    is_featured = models.BooleanField("Популярное", default=False)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=100)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "Место / маршрут"
        verbose_name_plural = "Места и маршруты"
        indexes = [models.Index(fields=["category", "status"])]

    @property
    def name(self):
        return self.tr("name")

    @property
    def summary(self):
        return self.tr("summary")

    @property
    def description(self):
        return self.tr("description")

    @property
    def duration_display(self):
        """'3–5' или '1' (слово «дней» добавим в шаблоне через перевод)."""
        lo, hi = self.duration_days_min, self.duration_days_max
        if lo and hi and lo != hi:
            return f"{lo}–{hi}"
        return str(lo or hi or "")

    def clean(self):
        super().clean()
        lo, hi = self.duration_days_min, self.duration_days_max
        if lo and hi and lo > hi:
            raise ValidationError({"duration_days_max": "«До» не может быть меньше «от»."})

    def __str__(self):
        return self.name_ru


# ───────────────────────── Статьи («Полезно знать») ─────────────────────────

class Article(TranslatedMixin, ContentBase):
    """Справочные материалы: экстренные номера, чек-листы, правила пребывания."""

    class Kind(models.TextChoices):
        EMERGENCY = "emergency", "Экстренные номера"
        CHECKLIST = "checklist", "Чек-лист"
        RULES = "rules", "Правила пребывания"
        GUIDE = "guide", "Справочная статья"
        ABOUT = "about", "О проекте"
        PRIVACY = "privacy", "Конфиденциальность"

    slug = models.SlugField("Код (латиницей)", max_length=120, unique=True)
    kind = models.CharField("Тип", max_length=12, choices=Kind.choices, default=Kind.GUIDE)

    title_ru = models.CharField("Заголовок (RU)", max_length=200)
    title_en = models.CharField("Заголовок (EN)", max_length=200)
    title_zh = models.CharField("Заголовок (中文)", max_length=200, blank=True)
    title_ky = models.CharField("Заголовок (Кыргызча)", max_length=200, blank=True)

    body_ru = models.TextField("Текст (RU)")
    body_en = models.TextField("Текст (EN)")
    body_zh = models.TextField("Текст (中文)", blank=True)
    body_ky = models.TextField("Текст (Кыргызча)", blank=True)

    sort_order = models.PositiveSmallIntegerField("Порядок", default=100)

    class Meta:
        ordering = ["kind", "sort_order", "id"]
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"

    @property
    def title(self):
        return self.tr("title")

    @property
    def body(self):
        return self.tr("body")

    def __str__(self):
        return self.title_ru