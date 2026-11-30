from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from django.conf import settings
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
import threading
import requests
from .models import ComparisonArticle, ContactMessage, CookieConsent
from bikes.models import Bike
from blog.models import Post


def get_client_ip(request):
    """Возвращает IP клиента, учитывая прокси."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def send_telegram_notification(name, email, message):
    """Отправляет уведомление в Telegram о новом сообщении, не задерживая ответ."""
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID

    if not token or not chat_id:
        print('TELEGRAM ERROR: token or chat_id not set')
        return

    text = (
        f'💬 Новое сообщение на Old Rebel\n\n'
        f'👤 Имя: {name}\n'
        f'📧 Email: {email}\n\n'
        f'📝 Сообщение:\n{message}'
    )

    def _send():
        try:
            url = f'https://api.telegram.org/bot{token}/sendMessage'
            response = requests.post(
                url,
                data={'chat_id': chat_id, 'text': text},
                timeout=5,
            )
            if response.status_code != 200:
                print(f'TELEGRAM ERROR: {response.text}')
        except Exception as e:
            print(f'TELEGRAM ERROR: {e}')

    threading.Thread(target=_send, daemon=True).start()


def index(request):
    breadcrumbs = [
        {'name': 'Главная', 'url': ''},
    ]
    return render(request, 'index.html', {'breadcrumbs': breadcrumbs})


def about(request):
    breadcrumbs = [
        {'name': 'О проекте', 'url': ''},
    ]
    return render(request, 'about.html', {'breadcrumbs': breadcrumbs})


def history(request):
    breadcrumbs = [
        {'name': 'История', 'url': ''},
    ]
    return render(request, 'history.html', {'breadcrumbs': breadcrumbs})


def models_list(request):
    era = request.GET.get('era', 'all')
    bikes = Bike.objects.all().order_by('years')

    if era == 'fx':
        bikes = bikes.filter(code__in=['FX', 'FXB', 'FXR'])
    elif era == 'evolution':
        bikes = bikes.filter(
            years__icontains='1991') | bikes.filter(
            years__icontains='1992') | bikes.filter(
            years__icontains='1993') | bikes.filter(
            years__icontains='1994') | bikes.filter(
            years__icontains='1995') | bikes.filter(
            years__icontains='1996') | bikes.filter(
            years__icontains='1997') | bikes.filter(
            years__icontains='1998')
    elif era == 'twincam88':
        bikes = bikes.filter(
            years__icontains='1999') | bikes.filter(
            years__icontains='2000') | bikes.filter(
            years__icontains='2001') | bikes.filter(
            years__icontains='2002') | bikes.filter(
            years__icontains='2003') | bikes.filter(
            years__icontains='2004') | bikes.filter(
            years__icontains='2005') | bikes.filter(
            years__icontains='2006')
    elif era == 'twincam96':
        bikes = bikes.filter(
            years__icontains='2007') | bikes.filter(
            years__icontains='2008') | bikes.filter(
            years__icontains='2009') | bikes.filter(
            years__icontains='2010') | bikes.filter(
            years__icontains='2011') | bikes.filter(
            years__icontains='2012') | bikes.filter(
            years__icontains='2013') | bikes.filter(
            years__icontains='2014') | bikes.filter(
            years__icontains='2015') | bikes.filter(
            years__icontains='2016') | bikes.filter(
            years__icontains='2017')

    paginator = Paginator(bikes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    breadcrumbs = [
        {'name': 'Модельный ряд', 'url': ''},
    ]

    return render(request, 'models.html', {
        'page_obj': page_obj,
        'bikes': page_obj.object_list,
        'breadcrumbs': breadcrumbs,
        'current_era': era,
    })


def comparison_list(request):
    articles = ComparisonArticle.objects.all().order_by('order')
    breadcrumbs = [
        {'name': 'Сравнительные материалы', 'url': ''},
    ]
    return render(request, 'comparison_list.html', {
        'articles': articles,
        'breadcrumbs': breadcrumbs
    })


def comparison_detail(request, slug):
    article = get_object_or_404(ComparisonArticle, slug=slug)
    breadcrumbs = [
        {'name': 'Сравнительные материалы', 'url': '/comparison/'},
        {'name': article.title, 'url': ''},
    ]

    # Связанные: все остальные сравнения (до 4 штук)
    other_articles = ComparisonArticle.objects.exclude(slug=slug).order_by('order')[:4]
    related = [
        {
            'title': a.title.upper(),
            'subtitle': a.preview[:80] + ('...' if len(a.preview) > 80 else ''),
            'url': f'/comparison/{a.slug}/',
        }
        for a in other_articles
    ]

    return render(request, 'comparison_detail.html', {
        'article': article,
        'breadcrumbs': breadcrumbs,
        'related_articles': related,
    })


def soa(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': ''},
    ]
    return render(request, 'soa.html', {'breadcrumbs': breadcrumbs})


def legal(request):
    breadcrumbs = [
        {'name': 'Юридическая информация', 'url': ''},
    ]
    return render(request, 'legal.html', {'breadcrumbs': breadcrumbs})


def privacy(request):
    breadcrumbs = [
        {'name': 'Политика конфиденциальности', 'url': ''},
    ]
    return render(request, 'privacy.html', {'breadcrumbs': breadcrumbs})


def sources(request):
    breadcrumbs = [
        {'name': 'Источники', 'url': ''},
    ]
    return render(request, 'sources.html', {'breadcrumbs': breadcrumbs})


def bike_detail(request, slug):
    bike = get_object_or_404(Bike, slug=slug)
    breadcrumbs = [
        {'name': 'Модели', 'url': '/models/'},
        {'name': bike.name, 'url': ''},
    ]

    # Связанные: потомок + 3 другие модели
    related = []

    # 1. Потомок (если есть)
    if bike.previous_model:
        related.append({
            'title': bike.previous_model.name.upper(),
            'subtitle': f"{bike.previous_model.years} • {bike.previous_model.code}",
            'url': f'/bikes/{bike.previous_model.slug}/',
        })

    # 2. Другие модели — исключаем текущую и уже добавленного потомка
    exclude_slugs = [bike.slug]
    if bike.previous_model:
        exclude_slugs.append(bike.previous_model.slug)

    other_bikes = Bike.objects.exclude(slug__in=exclude_slugs).order_by('years')

    # Ищем модели с похожим кодом (например, FXD → FXDX → FXDXT)
    code_prefix = bike.code[:3]
    similar = [b for b in other_bikes if b.code.startswith(code_prefix)][:3]

    # Если похожих мало — добираем по годам
    if len(similar) < 3:
        for b in other_bikes:
            if b not in similar:
                similar.append(b)
            if len(similar) >= 3:
                break

    for b in similar[:3]:
        related.append({
            'title': b.name.upper(),
            'subtitle': f"{b.years} • {b.code}",
            'url': f'/bikes/{b.slug}/',
        })

    return render(request, 'bikes/detail.html', {
        'bike': bike,
        'breadcrumbs': breadcrumbs,
        'related_articles': related,
    })


def contact(request):
    breadcrumbs = [
        {'name': 'Контакты', 'url': ''},
    ]
    return render(request, 'contact.html', {'breadcrumbs': breadcrumbs})


def contact_submit(request):
    if request.method != 'POST':
        return redirect('contact')

    # Honeypot: боты заполняют скрытое поле, люди его не видят
    if request.POST.get('website'):
        messages.success(request, 'Сообщение отправлено! Мы ответим вам в ближайшее время.')
        return redirect('contact')

    name = (request.POST.get('name') or '').strip()
    email = (request.POST.get('email') or '').strip()
    message = (request.POST.get('message') or '').strip()
    consent = request.POST.get('consent')

    # Проверка согласия на обработку ПДн
    if not consent:
        messages.error(request, 'Необходимо согласие на обработку персональных данных.')
        return redirect('contact')

    if not name or not email or not message:
        messages.error(request, 'Заполните имя, email и сообщение.')
        return redirect('contact')

    if '@' not in email or '.' not in email.split('@')[-1]:
        messages.error(request, 'Проверьте адрес электронной почты.')
        return redirect('contact')

    if len(name) > 100 or len(email) > 254 or len(message) > 5000:
        messages.error(request, 'Слишком длинное имя, адрес или сообщение.')
        return redirect('contact')

    # Сохраняем в базу данных
    ContactMessage.objects.create(name=name, email=email, message=message)

    # Отправляем уведомление в Telegram (в фоне)
    send_telegram_notification(name, email, message)

    messages.success(request, 'Сообщение отправлено! Мы ответим вам в ближайшее время.')
    return redirect('contact')


@require_POST
def cookie_consent_submit(request):
    """Сохраняет выбор пользователя по cookie."""
    consent = request.POST.get('consent') == 'accepted'
    ip = get_client_ip(request)
    ua = request.META.get('HTTP_USER_AGENT', '')

    CookieConsent.objects.create(
        ip_address=ip,
        user_agent=ua,
        consent_given=consent,
    )

    response = JsonResponse({'status': 'ok', 'consent': consent})
    # Cookie на 1 год
    response.set_cookie(
        'cookie_consent',
        'accepted' if consent else 'rejected',
        max_age=60 * 60 * 24 * 365,
        samesite='Lax',
    )
    return response


# === СЫНЫ АНАРХИИ: СТАТЬИ О ГЕРОЯХ ===

def soa_jax(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Джекс Теллер', 'url': ''},
    ]
    related = [
        {'title': 'КЛЭЙ МОРРОУ', 'subtitle': '2008 Dyna Super Glide', 'url': '/soa/clay-morrow/'},
        {'title': 'ОППИ УИНСТОН', 'subtitle': '2001 Dyna Super Glide Sport', 'url': '/soa/opie-winston/'},
        {'title': 'ТИГ ТРЕЙГЕР', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/tig-trager/'},
    ]
    return render(request, 'soa_heroes/jax-teller.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


def soa_clay(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Клэй Морроу', 'url': ''},
    ]
    related = [
        {'title': 'ДЖЕКС ТЕЛЛЕР', 'subtitle': '2003 FXDX Dyna Super Glide Sport', 'url': '/soa/jax-teller/'},
        {'title': 'ТИГ ТРЕЙГЕР', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/tig-trager/'},
        {'title': 'ОППИ УИНСТОН', 'subtitle': '2001 Dyna Super Glide Sport', 'url': '/soa/opie-winston/'},
    ]
    return render(request, 'soa_heroes/clay-morrow.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


def soa_tig(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Тиг Трейгер', 'url': ''},
    ]
    related = [
        {'title': 'ДЖЕКС ТЕЛЛЕР', 'subtitle': '2003 FXDX Dyna Super Glide Sport', 'url': '/soa/jax-teller/'},
        {'title': 'ЧИБС ТЕЛФОРД', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/chibs-telford/'},
        {'title': 'ОППИ УИНСТОН', 'subtitle': '2001 Dyna Super Glide Sport', 'url': '/soa/opie-winston/'},
    ]
    return render(request, 'soa_heroes/tig-trager.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


def soa_chibs(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Чибс Телфорд', 'url': ''},
    ]
    related = [
        {'title': 'ТИГ ТРЕЙГЕР', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/tig-trager/'},
        {'title': 'ДЖЕКС ТЕЛЛЕР', 'subtitle': '2003 FXDX Dyna Super Glide Sport', 'url': '/soa/jax-teller/'},
        {'title': 'ШУСТРЫЙ', 'subtitle': '2007 Dyna Street Bob (Twin Cam 110)', 'url': '/soa/juice-ortiz/'},
    ]
    return render(request, 'soa_heroes/chibs-telford.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


def soa_juice(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Шустрый', 'url': ''},
    ]
    related = [
        {'title': 'ЧИБС ТЕЛФОРД', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/chibs-telford/'},
        {'title': 'ХЭППИ ЛОУМЕН', 'subtitle': '2011 Dyna Street Bob', 'url': '/soa/happy-lowman/'},
        {'title': 'ДЖЕКС ТЕЛЛЕР', 'subtitle': '2003 FXDX Dyna Super Glide Sport', 'url': '/soa/jax-teller/'},
    ]
    return render(request, 'soa_heroes/juice-ortiz.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


def soa_happy(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Хэппи Лоумен', 'url': ''},
    ]
    related = [
        {'title': 'ТИГ ТРЕЙГЕР', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/tig-trager/'},
        {'title': 'ДЖЕКС ТЕЛЛЕР', 'subtitle': '2003 FXDX Dyna Super Glide Sport', 'url': '/soa/jax-teller/'},
        {'title': 'ШУСТРЫЙ', 'subtitle': '2007 Dyna Street Bob (Twin Cam 110)', 'url': '/soa/juice-ortiz/'},
    ]
    return render(request, 'soa_heroes/happy-lowman.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


def soa_opie(request):
    breadcrumbs = [
        {'name': 'Сыны Анархии', 'url': '/soa/'},
        {'name': 'Оппи Уинстон', 'url': ''},
    ]
    related = [
        {'title': 'ДЖЕКС ТЕЛЛЕР', 'subtitle': '2003 FXDX Dyna Super Glide Sport', 'url': '/soa/jax-teller/'},
        {'title': 'КЛЭЙ МОРРОУ', 'subtitle': '2008 Dyna Super Glide', 'url': '/soa/clay-morrow/'},
        {'title': 'ТИГ ТРЕЙГЕР', 'subtitle': '2006 FXDBI Dyna Street Bob', 'url': '/soa/tig-trager/'},
    ]
    return render(request, 'soa_heroes/opie-winston.html', {'breadcrumbs': breadcrumbs, 'related_articles': related})


# === SITEMAP ===

def sitemap_view(request):
    bikes = Bike.objects.all()
    comparison_articles = ComparisonArticle.objects.all().order_by('order')
    xml = render_to_string('sitemap.xml', {
        'bikes': bikes,
        'comparison_articles': comparison_articles,
    })
    return HttpResponse(xml, content_type='application/xml')


# === ПОИСК ПО САЙТУ ===

# Статьи о «Сынах Анархии» — статические страницы, ищем по ключевым словам
SOA_PAGES = [
    {
        'title': 'Джекс Теллер',
        'url': '/soa/jax-teller/',
        'hint': '2003 FXDX Dyna Super Glide Sport',
        'keywords': 'джекс теллер jax teller fxd x dyna super glide sport 2003 сыны анархии soa',
    },
    {
        'title': 'Клэй Морроу',
        'url': '/soa/clay-morrow/',
        'hint': '2008 Dyna Super Glide',
        'keywords': 'клэй морроу clay morrow dyna super glide 2008 сыны анархии soa',
    },
    {
        'title': 'Тиг Трейгер',
        'url': '/soa/tig-trager/',
        'hint': '2006 FXDBI Dyna Street Bob',
        'keywords': 'тиг трейгер tig trager fxdb street bob 2006 сыны анархии soa',
    },
    {
        'title': 'Чибс Телфорд',
        'url': '/soa/chibs-telford/',
        'hint': '2006 FXDBI Dyna Street Bob',
        'keywords': 'чибс телфорд chibs telford street bob 2006 сыны анархии soa',
    },
    {
        'title': 'Шустрый (Джуис Ортис)',
        'url': '/soa/juice-ortiz/',
        'hint': '2007 Dyna Street Bob, Twin Cam 110',
        'keywords': 'шустрый джуис ортис juice ortiz street bob 2007 twin cam 110 сыны анархии soa',
    },
    {
        'title': 'Хэппи Лоумен',
        'url': '/soa/happy-lowman/',
        'hint': '2011 Dyna Street Bob',
        'keywords': 'хэппи лоумен happy lowman street bob 2011 сыны анархии soa',
    },
    {
        'title': 'Оппи Уинстон',
        'url': '/soa/opie-winston/',
        'hint': '2001 Dyna Super Glide Sport',
        'keywords': 'оппи уинстон opie winston super glide sport 2001 сыны анархии soa',
    },
]


def search(request):
    query = (request.GET.get('q') or '').strip()

    bikes_found = []
    articles_found = []
    posts_found = []
    soa_found = []

    if query:
        needle = query.lower()

        bikes_found = list(Bike.objects.filter(
            Q(name__icontains=query)
            | Q(code__icontains=query)
            | Q(years__icontains=query)
            | Q(engine__icontains=query)
            | Q(description__icontains=query)
        ).order_by('years')[:30])
        bikes_found.sort(
            key=lambda bike: 0 if needle in bike.name.lower() or needle in bike.code.lower() else 1
        )

        articles_found = list(ComparisonArticle.objects.filter(
            Q(title__icontains=query)
            | Q(preview__icontains=query)
            | Q(content__icontains=query)
        ).order_by('order')[:20])
        articles_found.sort(
            key=lambda article: 0 if needle in article.title.lower() else 1
        )

        posts_found = list(Post.objects.filter(is_published=True).filter(
            Q(title__icontains=query)
            | Q(preview__icontains=query)
            | Q(content__icontains=query)
        )[:20])

        soa_found = [
            page for page in SOA_PAGES
            if needle in page['title'].lower() or needle in page['keywords'].lower()
        ]

    total = (
        len(bikes_found)
        + len(articles_found)
        + len(posts_found)
        + len(soa_found)
    )

    breadcrumbs = [{'name': 'Поиск', 'url': ''}]

    return render(request, 'search.html', {
        'query': query,
        'total': total,
        'bikes_found': bikes_found,
        'articles_found': articles_found,
        'posts_found': posts_found,
        'soa_found': soa_found,
        'breadcrumbs': breadcrumbs,
    })
