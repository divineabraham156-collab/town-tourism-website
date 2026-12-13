from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('history/', views.history, name='history'),
    path('history/<int:pk>/', views.history_detail, name='history_detail'),
    path('royal-lineage/', views.lineage, name='lineage'),
    path('festivals/', views.festivals, name='festivals'),
    path('gallery/', views.gallery, name='gallery'),
    path('news/', views.news_list, name='news_list'),
    path('news/rss/', views.news_feed, name='news_feed'),
    path('news/author/<slug:author_slug>/', views.author_articles, name='author_articles'),
    path('news/<slug:slug>/', views.news_detail, name='news_detail'),
    path('events/', views.events, name='events'),
    path('events.ics', views.events_ics, name='events_ics'),
    path('events/<slug:slug>/', views.event_detail, name='event_detail'),
    path('contact/', views.contact, name='contact'),
]
