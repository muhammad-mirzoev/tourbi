"""
Словарь переводов интерфейса.
Ключ -> {код_языка: текст}. Новый текст = новая запись.
Если перевода нет, берётся английский, затем русский.
"""

STRINGS = {
    "site.tagline": {
        "ru": "Кыргызстан — твой новый маршрут",
        "en": "Kyrgyzstan — your new route",
        "zh-hans": "吉尔吉斯斯坦——您的新旅程",
        "ky": "Кыргызстан — сенин жаңы маршрутуң",
    },
    "nav.home": {
        "ru": "Главная", "en": "Home", "zh-hans": "首页", "ky": "Башкы бет",
    },
    "nav.services": {
        "ru": "Сервисы", "en": "Services", "zh-hans": "服务", "ky": "Сервистер",
    },
    "nav.routes": {
        "ru": "Маршруты", "en": "Routes", "zh-hans": "路线", "ky": "Маршруттар",
    },
    "nav.profile": {
        "ru": "Профиль", "en": "Profile", "zh-hans": "我的", "ky": "Профиль",
    },
    "hero.title": {
        "ru": "Добро пожаловать в Кыргызстан!",
        "en": "Welcome to Kyrgyzstan!",
        "zh-hans": "欢迎来到吉尔吉斯斯坦！",
        "ky": "Кыргызстанга кош келдиңиз!",
    },
    "hero.text": {
        "ru": "BishTour — ваш удобный гид и помощник. Здесь вы найдёте всё, что нужно для комфортного пребывания, жизни и путешествий по Кыргызстану.",
        "en": "BishTour is your handy guide and assistant. Everything you need to stay, live and travel comfortably in Kyrgyzstan is here.",
        "zh-hans": "BishTour 是您的便捷向导和助手。在这里您可以找到在吉尔吉斯斯坦舒适停留、生活和旅行所需的一切。",
        "ky": "BishTour — ыңгайлуу гид жана жардамчыңыз. Кыргызстанда жайгашуу, жашоо жана саякаттоо үчүн керектүү нерсенин баары ушул жерде.",
    },
    "hero.cta": {
        "ru": "Откройте для себя страну",
        "en": "Discover the country",
        "zh-hans": "探索这个国家",
        "ky": "Өлкөнү ачыңыз",
    },
    "search.placeholder": {
        "ru": "Поиск по сервисам, сайтам, маршрутам…",
        "en": "Search services, sites, routes…",
        "zh-hans": "搜索服务、网站、路线…",
        "ky": "Сервис, сайт, маршрут боюнча издөө…",
    },
    "home.popular": {
        "ru": "Популярные приложения и сайты",
        "en": "Popular apps and sites",
        "zh-hans": "热门应用和网站",
        "ky": "Популярдуу тиркемелер жана сайттар",
    },
    "home.all": {
        "ru": "Все", "en": "All", "zh-hans": "全部", "ky": "Баары",
    },
    "lang.title": {
        "ru": "Выбор языка", "en": "Choose language",
        "zh-hans": "选择语言", "ky": "Тилди тандаңыз",
    },
    "lang.text": {
        "ru": "Пожалуйста, выберите предпочитаемый язык для использования сайта.",
        "en": "Please choose your preferred language for using the site.",
        "zh-hans": "请选择您偏好的网站语言。",
        "ky": "Сайтты колдонуу үчүн ыңгайлуу тилди тандаңыз.",
    },
    "stub.soon": {
        "ru": "Этот раздел скоро появится.",
        "en": "This section is coming soon.",
        "zh-hans": "此部分即将上线。",
        "ky": "Бул бөлүм жакында ачылат.",
    },
        "services.title": {
        "ru": "Все сервисы", "en": "All services",
        "zh-hans": "全部服务", "ky": "Бардык сервистер",
    },
    "services.subtitle": {
        "ru": "Полезные приложения, сайты и услуги для комфортной жизни в Кыргызстане.",
        "en": "Useful apps, websites and services for a comfortable life in Kyrgyzstan.",
        "zh-hans": "在吉尔吉斯斯坦舒适生活所需的实用应用、网站和服务。",
        "ky": "Кыргызстанда ыңгайлуу жашоо үчүн пайдалуу тиркемелер, сайттар жана кызматтар.",
    },
    "services.empty": {
        "ru": "Ничего не найдено.", "en": "Nothing found.",
        "zh-hans": "没有找到结果。", "ky": "Эч нерсе табылган жок.",
    },
    "btn.website": {
        "ru": "Перейти на сайт", "en": "Open website",
        "zh-hans": "访问网站", "ky": "Сайтка өтүү",
    },
    "detail.back": {
        "ru": "Назад", "en": "Back", "zh-hans": "返回", "ky": "Артка",
    },
    "detail.get_app": {
        "ru": "Скачать приложение", "en": "Get the app",
        "zh-hans": "下载应用", "ky": "Тиркемени жүктөө",
    },
    "detail.similar": {
        "ru": "Похожие сервисы", "en": "Similar services",
        "zh-hans": "类似服务", "ky": "Окшош сервистер",
    },
    "detail.disclaimer": {
        "ru": "Внешний сервис. BishTour не является его партнёром: мы только даём ссылки на официальные страницы.",
        "en": "External service. BishTour is not a partner of this service; we only link to official pages.",
        "zh-hans": "外部服务。BishTour 不是该服务的合作伙伴，我们仅提供官方页面链接。",
        "ky": "Тышкы сервис. BishTour бул сервистин өнөктөшү эмес, биз расмий беттерге гана шилтеме беребиз.",
    },
    "detail.verified": {
        "ru": "Проверено", "en": "Verified", "zh-hans": "核实日期", "ky": "Текшерилди",
    },
    "detail.stale": {
        "ru": "устарело", "en": "outdated", "zh-hans": "可能已过时", "ky": "эскирген",
    },
}

FALLBACK_CHAIN = ("en", "ru")

# код языка Django -> суффикс поля в моделях (name_ru, name_en, name_zh, name_ky)
LANG_SUFFIX = {
    "ru": "ru",
    "en": "en",
    "zh-hans": "zh",
    "ky": "ky",
}