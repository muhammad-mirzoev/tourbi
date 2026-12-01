from django.core.management.base import BaseCommand

from core.models import Category, Place, Service, Status

# slug, kind, эмодзи, ru, en, zh, ky
CATEGORIES = [
    ("maps",      "service", "🗺️", "Карты и навигация", "Maps & navigation", "地图与导航", "Карталар жана навигация"),
    ("transport", "service", "🚕", "Транспорт", "Transport", "交通", "Транспорт"),
    ("housing",   "service", "🏠", "Жильё", "Housing", "住宿", "Турак жай"),
    ("finance",   "service", "💳", "Финансы", "Finance", "金融", "Каржы"),
    ("telecom",   "service", "📶", "Связь", "Mobile & internet", "通信", "Байланыш"),
    ("lifestyle", "service", "🛍️", "Покупки и события", "Shopping & events", "购物与活动", "Соода жана иш-чаралар"),
    ("tours",     "service", "🧭", "Туризм", "Tourism", "旅游", "Туризм"),
    ("mountains", "place",   "🏔️", "Горы", "Mountains", "山脉", "Тоолор"),
    ("lakes",     "place",   "🏞️", "Озёра", "Lakes", "湖泊", "Көлдөр"),
    ("culture",   "place",   "🏛️", "Культура", "Culture", "文化", "Маданият"),
    ("active",    "place",   "🥾", "Активный отдых", "Active", "户外活动", "Активдүү эс алуу"),
]

# slug, название, буква, цвет, категория, на главной, ru, en
SERVICES = [
    ("2gis",         "2ГИС",         "2",  "#2bb24c", "maps",      True,  "Карты, маршруты, организации", "Maps, routes, businesses"),
    ("yandex-maps",  "Яндекс Карты", "Я",  "#fc3f1d", "maps",      False, "Пробки, общественный транспорт, такси", "Traffic, public transport, taxi"),
    ("google-maps",  "Google Maps",  "G",  "#4285f4", "maps",      False, "Привычные карты, сохранённые места, отзывы", "Familiar maps, saved places, reviews"),
    ("yandex-go",    "Yandex Go",    "Go", "#f5b800", "transport", True,  "Такси, доставка, еда", "Taxi, delivery, food"),
    ("indrive",      "inDrive",      "iD", "#7aa800", "transport", False, "Такси с ценой до поездки", "Taxi with the price shown before the ride"),
    ("house-kg",     "House.kg",     "H",  "#ff7a1a", "housing",   True,  "Аренда и покупка недвижимости", "Renting and buying property"),
    ("booking-kg",   "Booking.kg",   "B",  "#0b3d91", "housing",   True,  "Отели и жильё", "Hotels and stays"),
    ("lalago",       "Lalago",       "L",  "#7b2cbf", "lifestyle", True,  "Билеты, отели, развлечения", "Tickets, hotels, entertainment"),
    ("magazin-asia", "Магазин Asia", "A",  "#e5312b", "lifestyle", True,  "Продукты, товары для дома", "Groceries and home goods"),
    ("kaktus-media", "Kaktus.media", "K",  "#5cb82e", "lifestyle", True,  "Новости и события", "News and events"),
    ("obank",        "O!Bank",       "O!", "#e91e63", "finance",   True,  "Банкинг и платежи", "Banking and payments"),
    ("mega",         "Mega",         "M",  "#1e9b4b", "telecom",   True,  "Мобильная связь, интернет", "Mobile network and internet"),
    ("beeline",      "Beeline",      "B",  "#e0a800", "telecom",   False, "Мобильная связь и интернет", "Mobile network and internet"),
    ("ala-too",      "Ala-Too",      "A",  "#1e6fd9", "tours",     True,  "Туризм и путешествия", "Tourism and travel"),
]

# slug, категория, широта, долгота, сложность, дней от, до, ru, en, кратко ru, кратко en
PLACES = [
    ("issyk-kul", "lakes", "42.450000", "77.250000", "medium", 3, 5,
     "Иссык-Куль", "Issyk-Kul",
     "Крупное горное озеро: пляжи, посёлки и горные долины вокруг",
     "A large mountain lake with beaches, villages and valleys around it"),
    ("skazka-canyon", "active", "42.190000", "77.000000", "easy", 1, 1,
     "Каньон Сказка", "Skazka (Fairy Tale) Canyon",
     "Красные скалы причудливой формы на южном берегу Иссык-Куля",
     "Red rock formations of odd shapes on the south shore of Issyk-Kul"),
    ("ala-archa", "mountains", "42.550000", "74.490000", "medium", 1, 2,
     "Национальный парк Ала-Арча", "Ala-Archa National Park",
     "Горное ущелье и ледники недалеко от Бишкека",
     "A mountain gorge and glaciers not far from Bishkek"),
    ("song-kul", "lakes", "41.830000", "75.130000", "medium", 2, 4,
     "Сон-Куль", "Song-Kul",
     "Высокогорное озеро с летними пастбищами и юртами",
     "A high-altitude lake with summer pastures and yurts"),
]


class Command(BaseCommand):
    help = "Создаёт стартовые категории, сервисы и места (черновики). Безопасно запускать повторно."

    def handle(self, *args, **options):
        cats = {}
        for i, (slug, kind, icon, ru, en, zh, ky) in enumerate(CATEGORIES, start=1):
            cat, _ = Category.objects.get_or_create(slug=slug, defaults=dict(
                kind=kind, icon=icon, name_ru=ru, name_en=en, name_zh=zh, name_ky=ky, sort_order=i * 10))
            cats[slug] = cat

        for i, (slug, name, letter, color, cat, featured, ru, en) in enumerate(SERVICES, start=1):
            Service.objects.get_or_create(slug=slug, defaults=dict(
                name=name, icon_letter=letter, icon_color=color, category=cats[cat],
                is_featured=featured, short_ru=ru, short_en=en,
                status=Status.DRAFT, sort_order=i * 10))

        for i, (slug, cat, lat, lng, diff, dmin, dmax, ru, en, s_ru, s_en) in enumerate(PLACES, start=1):
            Place.objects.get_or_create(slug=slug, defaults=dict(
                category=cats[cat], lat=lat, lng=lng, difficulty=diff,
                duration_days_min=dmin, duration_days_max=dmax,
                name_ru=ru, name_en=en, summary_ru=s_ru, summary_en=s_en,
                is_featured=True, status=Status.DRAFT, sort_order=i * 10,
                source_name="Черновик: проверить координаты и описание"))

        self.stdout.write(self.style.SUCCESS(
            f"Готово. Категорий: {Category.objects.count()}, "
            f"сервисов: {Service.objects.count()}, мест: {Place.objects.count()}"))