from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Service, Status

SOURCE = "Официальные страницы сервиса и магазинов приложений"
PLAY = "https://play.google.com/store/apps/details?id="

# ── Подтверждено поиском 22.11.2026 ──
LINKS = {
    "2gis": dict(google_play_url=PLAY + "ru.dublgis.dgismobile",
                 app_store_url="https://apps.apple.com/kg/app/id481627348"),
    "yandex-maps": dict(google_play_url=PLAY + "ru.yandex.yandexmaps",
                        app_store_url="https://apps.apple.com/app/id313877526"),
    "google-maps": dict(website_url="https://www.google.com/maps",
                        app_store_url="https://apps.apple.com/app/id585027354"),
    "yandex-go": dict(website_url="https://taxi.yandex.com",
                      app_store_url="https://apps.apple.com/app/id472650686"),
    "indrive": dict(app_store_url="https://apps.apple.com/app/id780125801"),
    "house-kg": dict(website_url="https://house.kg",
                     google_play_url=PLAY + "com.espiru.housekg",
                     app_store_url="https://apps.apple.com/app/id1437815318"),
    "booking-kg": dict(website_url="https://www.booking.com/country/kg.html"),
    "kaktus-media": dict(website_url="https://kaktus.media"),
    "obank": dict(website_url="https://obank.kg",
                  google_play_url=PLAY + "kg.o.nurtelecom",
                  app_store_url="https://apps.apple.com/app/id1257075492"),
    "mega": dict(website_url="https://mega24.kg",
                 google_play_url=PLAY + "kg.megacom.fun",
                 app_store_url="https://apps.apple.com/app/id1501289212"),
    "beeline": dict(website_url="https://beeline.kg/ky/mobile-app",
                    app_store_url="https://apps.apple.com/app/id842425573"),
}

# ── Не подтверждено поиском: записываются только с --with-unverified, проверьте вручную ──
UNVERIFIED = {
    "2gis": dict(website_url="https://2gis.kg"),
    "yandex-go": dict(google_play_url=PLAY + "ru.yandex.taxi"),
    "indrive": dict(website_url="https://indrive.com", google_play_url=PLAY + "sinet.startup.inDriver"),
    "google-maps": dict(google_play_url=PLAY + "com.google.android.apps.maps"),
    "beeline": dict(google_play_url=PLAY + "kg.beeline.odp"),
}

# ── Описания (ru, en): короткие, без непроверенных обещаний ──
DESCRIPTIONS = {
    "2gis": ("Поможет найти организации, построить маршрут и узнать график работы. Город можно скачать заранее, чтобы пользоваться картой без интернета.",
             "Find businesses, build routes and check opening hours. You can download a city in advance to use the map offline."),
    "yandex-maps": ("Пробки, общественный транспорт и вызов такси прямо с маршрута.",
                    "Traffic, public transport and taxi booking right from your route."),
    "google-maps": ("Привычный интерфейс для гостей: сохранённые места, отзывы, офлайн-карты.",
                    "A familiar interface for visitors: saved places, reviews and offline maps."),
    "yandex-go": ("Такси, доставка и еда. Иностранные банковские карты могут работать нестабильно, поэтому держите немного наличных или используйте inDrive.",
                  "Taxi, delivery and food. Foreign bank cards may not always work, so keep some cash or use inDrive."),
    "indrive": ("Такси, где цену можно обсудить с водителем до поездки.",
                "A taxi app where you can agree on the price with the driver before the ride."),
    "house-kg": ("Долгосрочная аренда и покупка недвижимости. Договор заключайте письменно и не вносите предоплату без осмотра.",
                 "Long-term rentals and property purchase. Always sign a written contract and never pay in advance without viewing."),
    "booking-kg": ("Отели, гостевые дома и хостелы по всему Кыргызстану, включая Иссык-Куль и Каракол.",
                   "Hotels, guest houses and hostels across Kyrgyzstan, including Issyk-Kul and Karakol."),
    "kaktus-media": ("Новости и события Кыргызстана.", "News and events in Kyrgyzstan."),
    "obank": ("Банкинг и платежи в приложении «Мой О!»: переводы, QR-оплата, карты. Работает с SIM любого оператора Кыргызстана.",
              "Banking and payments in the «My O!» app: transfers, QR payments, cards. Works with any Kyrgyz SIM."),
    "mega": ("Государственный оператор MEGA (MegaCom): тарифы, пополнение и eSIM в приложении MEGA24.",
             "State operator MEGA (MegaCom): plans, top-ups and eSIM in the MEGA24 app."),
    "beeline": ("Мобильная связь и интернет. Для покупки SIM обычно нужен паспорт.",
                "Mobile network and internet. A passport is usually required to buy a SIM."),
}

SIMILAR = {
    "2gis": ["yandex-maps", "google-maps"],
    "yandex-maps": ["2gis", "google-maps"],
    "google-maps": ["2gis", "yandex-maps"],
    "yandex-go": ["indrive"],
    "indrive": ["yandex-go"],
    "mega": ["beeline", "obank"],
    "beeline": ["mega", "obank"],
}


class Command(BaseCommand):
    help = "Проставляет проверенные ссылки и описания сервисов; публикует сервисы с подтверждёнными ссылками."

    def add_arguments(self, parser):
        parser.add_argument("--with-unverified", action="store_true",
                            help="Также записать ссылки, не подтверждённые поиском (проверьте их вручную!)")

    def handle(self, *args, **opts):
        today = timezone.localdate()

        # На макете «Booking.kg», но подтверждён Booking.com
        Service.objects.filter(slug="booking-kg", name="Booking.kg").update(name="Booking.com")

        data = {slug: dict(v) for slug, v in LINKS.items()}
        if opts["with_unverified"]:
            for slug, extra in UNVERIFIED.items():
                data.setdefault(slug, {}).update(extra)

        published = []
        for slug, links in data.items():
            s = Service.objects.filter(slug=slug).first()
            if not s:
                self.stdout.write(self.style.WARNING(f"Нет сервиса {slug}: сначала seed_demo"))
                continue
            for field, value in links.items():
                if not getattr(s, field):          # не затираем ручные правки
                    setattr(s, field, value)
            ru, en = DESCRIPTIONS.get(slug, ("", ""))
            s.description_ru = s.description_ru or ru
            s.description_en = s.description_en or en
            s.source_name = s.source_name or SOURCE
            s.last_verified_at = s.last_verified_at or today
            if s.status == Status.DRAFT:
                s.status = Status.PUBLISHED
            try:
                s.full_clean()
            except ValidationError as e:
                self.stdout.write(self.style.ERROR(f"{slug}: {'; '.join(e.messages)}"))
                continue
            s.save()
            published.append(slug)

        for slug, others in SIMILAR.items():
            s = Service.objects.filter(slug=slug).first()
            if s:
                s.similar.add(*Service.objects.filter(slug__in=others))

        self.stdout.write(self.style.SUCCESS(f"Опубликовано сервисов: {len(published)}"))
        pending = Service.objects.filter(status=Status.DRAFT).values_list("name", flat=True)
        if pending:
            self.stdout.write(self.style.WARNING("Остались черновиками (нет подтверждённых ссылок): " + ", ".join(pending)))
        if not opts["with_unverified"]:
            self.stdout.write("Неподтверждённые ссылки пропущены. Флаг --with-unverified добавит их для ручной проверки.")