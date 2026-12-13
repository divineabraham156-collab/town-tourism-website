from django.contrib import admin

from .models import EventItem, GalleryItem, NewsArticle


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "published_at")
    search_fields = ("title", "summary")


@admin.register(EventItem)
class EventItemAdmin(admin.ModelAdmin):
    list_display = ("title", "event_date", "location")
    search_fields = ("title", "location")


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("title", "caption", "created_at")
    search_fields = ("title", "caption")
