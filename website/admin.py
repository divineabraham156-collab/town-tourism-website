from django.contrib import admin

from .models import (
    ContactMessage,
    Event,
    EventRSVP,
    GalleryImage,
    GalleryVideo,
    HistoryEntry,
    NewsArticle,
    RoyalLineage,
)


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_featured', 'created_at')
    list_filter = ('category', 'is_featured')
    search_fields = ('title', 'description')
    list_editable = ('is_featured',)


@admin.register(GalleryVideo)
class GalleryVideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published_date', 'is_published', 'views')
    list_filter = ('is_published', 'published_date')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_published',)
    date_hierarchy = 'published_date'


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'start_date', 'location', 'is_upcoming')
    list_filter = ('event_type', 'is_upcoming')
    search_fields = ('title', 'location')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'start_date'


@admin.register(EventRSVP)
class EventRSVPAdmin(admin.ModelAdmin):
    list_display = ('event', 'name', 'email', 'guests', 'created_at', 'is_confirmed')
    list_filter = ('is_confirmed', 'created_at')
    search_fields = ('name', 'email', 'notes')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')
    list_editable = ('is_read',)

    def has_add_permission(self, request):
        return False


@admin.register(RoyalLineage)
class RoyalLineageAdmin(admin.ModelAdmin):
    list_display = ('name', 'title', 'reign_start', 'reign_end', 'order')
    list_editable = ('order',)
    search_fields = ('name', 'title')


@admin.register(HistoryEntry)
class HistoryEntryAdmin(admin.ModelAdmin):
    list_display = ('title', 'period', 'year', 'order')
    list_filter = ('period',)
    list_editable = ('order',)
    search_fields = ('title', 'content')
