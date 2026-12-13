from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.db import models
from django.utils import timezone
from django.urls import reverse

try:
    from PIL import Image
except ImportError:
    Image = None


class GalleryImage(models.Model):
    CATEGORY_CHOICES = [
        ('tradition', 'Tradition'),
        ('festival', 'Festival'),
        ('royal', 'Royal'),
        ('landscape', 'Landscape'),
        ('artifact', 'Artifact'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='gallery/')
    thumbnail = models.ImageField(upload_to='gallery/thumbnails/', blank=True, null=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='tradition')
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if Image and self.image and not self.thumbnail:
            try:
                self.generate_thumbnail()
            except Exception:
                pass

    def generate_thumbnail(self, width=640):
        if not self.image:
            return
        try:
            self.image.seek(0)
        except Exception:
            pass
        with Image.open(self.image) as img:
            img = img.convert('RGB')
            img.thumbnail((width, width), Image.LANCZOS)
            thumb_io = BytesIO()
            img.save(thumb_io, format='JPEG', quality=75)
            filename = Path(self.image.name).name
            thumb_name = f"thumb_{filename}"
            self.thumbnail.save(thumb_name, ContentFile(thumb_io.getvalue()), save=False)
            GalleryImage.objects.filter(pk=self.pk).update(thumbnail=self.thumbnail.name)

    @property
    def srcset(self):
        if not self.image:
            return ""
        base = self.thumbnail.url if self.thumbnail else self.image.url
        return f"{base} 640w, {self.image.url} 1200w"


class GalleryVideo(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video_file = models.FileField(upload_to='videos/', blank=True, null=True)
    youtube_url = models.URLField(blank=True, null=True)
    thumbnail = models.ImageField(upload_to='video_thumbnails/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class NewsArticle(models.Model):
    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    excerpt = models.TextField(max_length=500)
    content = models.TextField()
    featured_image = models.ImageField(upload_to='news/')
    author = models.CharField(max_length=100, default='Epinmi Akoko Kingdom')
    tags = models.CharField(max_length=200, blank=True)
    published_date = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)
    views = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-published_date']
        verbose_name_plural = 'News Articles'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('news_detail', kwargs={'slug': self.slug})

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    @property
    def author_slug(self):
        return self.author.lower().replace(' ', '-')


class Event(models.Model):
    EVENT_TYPES = [
        ('festival', 'Festival'),
        ('ceremony', 'Ceremony'),
        ('meeting', 'Meeting'),
        ('cultural', 'Cultural Display'),
    ]

    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default='cultural')
    description = models.TextField()
    location = models.CharField(max_length=300)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(blank=True, null=True)
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    is_upcoming = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_date']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('event_detail', kwargs={'slug': self.slug})

    @property
    def display_date(self):
        if self.end_date:
            return f"{self.start_date.strftime('%d %b %Y')} - {self.end_date.strftime('%d %b %Y')}"
        return self.start_date.strftime('%d %b %Y')

    @property
    def map_query(self):
        return self.location.replace(' ', '+')


class EventRSVP(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='rsvps')
    name = models.CharField(max_length=200)
    email = models.EmailField()
    guests = models.PositiveIntegerField(default=1)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_confirmed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"RSVP for {self.event.title} from {self.name}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=300)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Message from {self.name}"


class RoyalLineage(models.Model):
    name = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    reign_start = models.PositiveIntegerField(blank=True, null=True)
    reign_end = models.PositiveIntegerField(blank=True, null=True)
    biography = models.TextField()
    portrait = models.ImageField(upload_to='lineage/', blank=True, null=True)
    source = models.CharField(max_length=255, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'Royal Lineages'

    def __str__(self):
        return f"{self.name} - {self.title}"

    @property
    def reign_display(self):
        if self.reign_start and self.reign_end:
            return f"{self.reign_start} - {self.reign_end}"
        elif self.reign_start:
            return f"{self.reign_start} - Present"
        elif self.reign_end:
            return f"Until {self.reign_end}"
        return "Reign period unrecorded"

class HistoryEntry(models.Model):
    PERIODS = [
        ('ancient', 'Ancient Era'),
        ('pre_colonial', 'Pre-Colonial'),
        ('colonial', 'Colonial Era'),
        ('modern', 'Modern Era'),
    ]

    title = models.CharField(max_length=300)
    period = models.CharField(max_length=20, choices=PERIODS)
    year = models.CharField(max_length=50, blank=True)
    source = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    image = models.ImageField(upload_to='history/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'History Entries'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('history_detail', kwargs={'pk': self.pk})
