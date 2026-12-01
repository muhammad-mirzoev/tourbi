from django import template
from django.urls import translate_url
from django.utils.translation import get_language

from core.i18n import STRINGS, FALLBACK_CHAIN

register = template.Library()


@register.simple_tag
def t(key):
    """{% t "nav.home" %} -> текст на текущем языке."""
    lang = get_language() or "ru"
    entry = STRINGS.get(key)
    if not entry:
        return key  # если ключа нет, это сразу видно на странице
    for code in (lang, *FALLBACK_CHAIN):
        if entry.get(code):
            return entry[code]
    return key


@register.simple_tag(takes_context=True)
def switch_lang_url(context, lang_code):
    """
    Адрес ТЕКУЩЕЙ страницы на другом языке:
    /ru/routes/ -> /en/routes/
    """
    request = context["request"]
    return translate_url(request.get_full_path(), lang_code)