from django.contrib import messages
from django.contrib.syndication.views import Feed
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.feedgenerator import Rss201rev2Feed

from .forms import ContactForm, RSVPForm
from .models import (
    Event,
    EventRSVP,
    GalleryImage,
    GalleryVideo,
    HistoryEntry,
    NewsArticle,
    RoyalLineage,
)


def _get_upcoming_events():
    now = timezone.now()
    return Event.objects.filter(is_upcoming=True).filter(
        Q(start_date__gte=now) | Q(end_date__gte=now)
    )


def _get_past_events():
    now = timezone.now()
    expired = Q(start_date__lt=now) & (Q(end_date__lt=now) | Q(end_date__isnull=True))
    return Event.objects.filter(Q(is_upcoming=False) | expired)


def home(request):
    featured_images = GalleryImage.objects.filter(is_featured=True)[:4]
    latest_news = NewsArticle.objects.filter(is_published=True)[:3]
    upcoming_events = _get_upcoming_events()[:3]
    history_entries = HistoryEntry.objects.all()[:3]
    rulers = RoyalLineage.objects.all()[:3]
    context = {
        'featured_images': featured_images,
        'latest_news': latest_news,
        'upcoming_events': upcoming_events,
        'history_entries': history_entries,
        'rulers': rulers,
    }
    return render(request, 'website/home.html', context)


def history(request):
    entries = HistoryEntry.objects.all()
    return render(request, 'website/history.html', {'entries': entries})


def history_detail(request, pk):
    entry = get_object_or_404(HistoryEntry, pk=pk)
    return render(request, 'website/history_detail.html', {'entry': entry})


def lineage(request):
    rulers = RoyalLineage.objects.all()
    return render(request, 'website/lineage.html', {'rulers': rulers})


def festivals(request):
    events = Event.objects.filter(event_type='festival')
    return render(request, 'website/festivals.html', {'events': events})


def gallery(request):
    category = request.GET.get('category', '').strip().lower()
    image_list = GalleryImage.objects.all()
    if category and category in dict(GalleryImage.CATEGORY_CHOICES):
        image_list = image_list.filter(category=category)
    videos = GalleryVideo.objects.all()
    past_events = Event.objects.filter(is_upcoming=False)[:6]
    paginator = Paginator(image_list, 12)
    page_number = request.GET.get('page')
    images = paginator.get_page(page_number)
    return render(request, 'website/gallery.html', {
        'images': images,
        'videos': videos,
        'past_events': past_events,
        'page_obj': images,
        'selected_category': category,
        'categories': GalleryImage.CATEGORY_CHOICES,
    })


def news_list(request):
    articles = NewsArticle.objects.filter(is_published=True)
    query = request.GET.get('q', '').strip()
    tag = request.GET.get('tag', '').strip()
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(content__icontains=query) | Q(excerpt__icontains=query)
        ).distinct()
    if tag:
        articles = articles.filter(tags__icontains=tag)
    paginator = Paginator(articles, 9)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)
    return render(request, 'website/news_list.html', {
        'articles': articles_page,
        'query': query,
        'tag': tag
    })


def news_detail(request, slug):
    article = get_object_or_404(NewsArticle, slug=slug, is_published=True)
    NewsArticle.objects.filter(pk=article.pk).update(views=F('views') + 1)
    article.refresh_from_db(fields=['views'])
    related = NewsArticle.objects.filter(is_published=True).exclude(id=article.id)[:3]
    return render(request, 'website/news_detail.html', {'article': article, 'related': related})


def author_articles(request, author_slug):
    author_name = author_slug.replace('-', ' ')
    articles = NewsArticle.objects.filter(is_published=True, author__iexact=author_name)
    if not articles.exists():
        articles = NewsArticle.objects.filter(is_published=True, author__icontains=author_name)
    paginator = Paginator(articles, 9)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)
    display_name = articles_page[0].author if articles_page else author_name.title()
    return render(request, 'website/author_articles.html', {
        'articles': articles_page,
        'author_name': display_name,
        'author_slug': author_slug,
    })


class LatestNewsFeed(Feed):
    title = "Epinmi Akoko Kingdom - News & Articles"
    link = "/news/"
    description = "Latest news, cultural articles, and announcements from Epinmi Akoko Kingdom."
    feed_type = Rss201rev2Feed

    def items(self):
        return NewsArticle.objects.filter(is_published=True)[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.excerpt

    def item_pubdate(self, item):
        return item.published_date


news_feed = LatestNewsFeed()


def events(request):
    upcoming = _get_upcoming_events()
    past = _get_past_events()
    return render(request, 'website/events.html', {'upcoming_events': upcoming, 'past_events': past})


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if request.method == 'POST':
        form = RSVPForm(request.POST)
        if form.is_valid():
            rsvp = form.save(commit=False)
            rsvp.event = event
            rsvp.save()
            messages.success(request, 'Your RSVP has been submitted successfully.')
            return redirect(event.get_absolute_url())
    else:
        form = RSVPForm()
    return render(request, 'website/event_detail.html', {'event': event, 'form': form})


def events_ics(request):
    events = _get_upcoming_events()
    lines = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//Epinmi Akoko Heritage//EN',
    ]
    for event in events:
        uid = f"{event.slug}@epinmiakoko.ng"
        clean_desc = event.description.replace('\r\n', ' ').replace('\n', ' ')
        lines.extend([
            'BEGIN:VEVENT',
            f'UID:{uid}',
            f'DTSTAMP:{event.start_date.strftime("%Y%m%dT%H%M%SZ")}',
            f'DTSTART:{event.start_date.strftime("%Y%m%dT%H%M%SZ")}',
            f'DTEND:{(event.end_date or event.start_date).strftime("%Y%m%dT%H%M%SZ")}',
            f'SUMMARY:{event.title}',
            f'DESCRIPTION:{clean_desc}',
            f'LOCATION:{event.location}',
            f'URL:{request.build_absolute_uri(event.get_absolute_url())}',
            'END:VEVENT',
        ])
    lines.append('END:VCALENDAR')
    response = HttpResponse('\r\n'.join(lines), content_type='text/calendar')
    response['Content-Disposition'] = 'attachment; filename="events.ics"'
    return response


def contact(request):
    if request.method == 'POST':
        # simple honeypot check
        if request.POST.get('hp'):
            # silently ignore or redirect to avoid spam
            messages.error(request, 'Invalid submission.')
            return redirect('contact')

        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent successfully.')
            return redirect('contact')
    else:
        form = ContactForm()

    return render(request, 'website/contact.html', {'form': form})
