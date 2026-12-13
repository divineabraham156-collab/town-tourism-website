from django.shortcuts import render

from .models import EventItem, GalleryItem, NewsArticle


def home(request):
    news_items = NewsArticle.objects.all()[:3]
    event_items = EventItem.objects.all()[:3]
    gallery_items = GalleryItem.objects.all()[:4]
    return render(
        request,
        "heritage/index.html",
        {
            "news_items": news_items,
            "event_items": event_items,
            "gallery_items": gallery_items,
        },
    )
