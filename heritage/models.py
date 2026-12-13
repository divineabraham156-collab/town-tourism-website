from django.db import models


class NewsArticle(models.Model):
    title = models.CharField(max_length=200)
    summary = models.TextField()
    body = models.TextField(blank=True)
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title


class EventItem(models.Model):
    title = models.CharField(max_length=200)
    event_date = models.DateField()
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["event_date"]

    def __str__(self):
        return self.title


class GalleryItem(models.Model):
    title = models.CharField(max_length=200)
    image_url = models.URLField()
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
