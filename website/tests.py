from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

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


class WebsiteViewsTests(TestCase):
    def setUp(self):
        # Create sample data for test coverage
        small_gif = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff'
            b'\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00'
            b'\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
        )
        self.image_file = SimpleUploadedFile('test.gif', small_gif, content_type='image/gif')

        self.gallery_img = GalleryImage.objects.create(
            title='Royal Ceremony',
            category='royal',
            image=self.image_file,
            is_featured=True,
        )

        self.article = NewsArticle.objects.create(
            title='Historical Discovery',
            slug='historical-discovery',
            excerpt='A great historical insight into our past.',
            content='Full content of the discovery.',
            author='Epinmi Akoko Kingdom',
            tags='history, tradition',
            is_published=True,
        )

        self.event_upcoming = Event.objects.create(
            title='New Yam Festival',
            slug='new-yam-festival',
            event_type='festival',
            description='Annual thanksgiving and celebration of harvest.',
            location='Epinmi Palace Ground',
            start_date=timezone.now() + timezone.timedelta(days=10),
            is_upcoming=True,
        )

        self.event_past = Event.objects.create(
            title='Coronation Anniversary',
            slug='coronation-anniversary',
            event_type='ceremony',
            description='Celebration of royal coronation.',
            location='Palace Hall',
            start_date=timezone.now() - timezone.timedelta(days=30),
            is_upcoming=False,
        )

        self.history_entry = HistoryEntry.objects.create(
            title='Foundation of Epinmi',
            period='ancient',
            year='1400 AD',
            content='Details on the founding of the kingdom.',
            source='Oral Tradition',
        )

        self.ruler = RoyalLineage.objects.create(
            name='Kabiyesi Gbiri I',
            title='Olofun of Epinmi',
            reign_start=1920,
            reign_end=1965,
            biography='An illustrious monarch who united the communities.',
            order=1,
        )

    def test_homepage_renders_successfully(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Epinmi Akoko Kingdom')
        self.assertContains(response, 'New Yam Festival')

    def test_expired_events_marked_upcoming_appear_as_past(self):
        expired_event = Event.objects.create(
            title='Expired Community Gathering',
            slug='expired-community-gathering',
            event_type='ceremony',
            description='A past community gathering.',
            location='Epinmi Palace',
            start_date=timezone.now() - timezone.timedelta(days=30),
            end_date=timezone.now() - timezone.timedelta(days=29),
            is_upcoming=True,
        )

        homepage = self.client.get(reverse('home'))
        self.assertNotContains(homepage, expired_event.title)
        self.assertContains(homepage, 'Upcoming Events')

        events_page = self.client.get(reverse('events'))
        page_content = events_page.content.decode()
        self.assertIn(expired_event.title, page_content)
        self.assertGreater(page_content.index(expired_event.title), page_content.index('Past Events'))

        calendar = self.client.get(reverse('events_ics'))
        self.assertNotContains(calendar, expired_event.title)

    def test_history_pages_render(self):
        response = self.client.get(reverse('history'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Foundation of Epinmi')

        detail_response = self.client.get(reverse('history_detail', kwargs={'pk': self.history_entry.pk}))
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, 'Foundation of Epinmi')

    def test_royal_lineage_page(self):
        response = self.client.get(reverse('lineage'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Kabiyesi Gbiri I')
        self.assertContains(response, '1920 - 1965')

    def test_festivals_page(self):
        response = self.client.get(reverse('festivals'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'New Yam Festival')

    def test_gallery_page_and_filtering(self):
        response = self.client.get(reverse('gallery'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Royal Ceremony')

        filtered_response = self.client.get(reverse('gallery') + '?category=royal')
        self.assertEqual(filtered_response.status_code, 200)
        self.assertContains(filtered_response, 'Royal Ceremony')

    def test_news_list_search_and_detail(self):
        response = self.client.get(reverse('news_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Historical Discovery')

        search_res = self.client.get(reverse('news_list') + '?q=Discovery')
        self.assertEqual(search_res.status_code, 200)
        self.assertContains(search_res, 'Historical Discovery')

        detail_res = self.client.get(reverse('news_detail', kwargs={'slug': self.article.slug}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'Historical Discovery')
        self.article.refresh_from_db()
        self.assertEqual(self.article.views, 1)

    def test_author_articles_page(self):
        response = self.client.get(reverse('author_articles', kwargs={'author_slug': self.article.author_slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Historical Discovery')

    def test_news_rss_feed(self):
        response = self.client.get(reverse('news_feed'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('xml', response['Content-Type'])
        self.assertContains(response, 'Historical Discovery')

    def test_events_list_and_detail(self):
        response = self.client.get(reverse('events'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'New Yam Festival')

        detail_res = self.client.get(reverse('event_detail', kwargs={'slug': self.event_upcoming.slug}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'New Yam Festival')

    def test_events_ics_calendar(self):
        response = self.client.get(reverse('events_ics'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/calendar')
        self.assertContains(response, 'BEGIN:VCALENDAR')
        self.assertContains(response, 'New Yam Festival')

    def test_contact_submission_and_honeypot(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Contact Us')

        post_res = self.client.post(reverse('contact'), {
            'name': 'Adeola Johnson',
            'email': 'adeola@example.com',
            'subject': 'Heritage Inquiry',
            'message': 'Hello, I would like to learn more about the festival dates.',
        })
        self.assertEqual(post_res.status_code, 302)
        self.assertTrue(ContactMessage.objects.filter(email='adeola@example.com').exists())

        # Spam honeypot
        bot_res = self.client.post(reverse('contact'), {
            'name': 'Bot',
            'email': 'bot@example.com',
            'subject': 'Buy crypto',
            'message': 'spam',
            'hp': 'I am a bot',
        })
        self.assertEqual(bot_res.status_code, 302)
        self.assertFalse(ContactMessage.objects.filter(email='bot@example.com').exists())

    def test_event_rsvp_submission(self):
        rsvp_res = self.client.post(reverse('event_detail', kwargs={'slug': self.event_upcoming.slug}), {
            'name': 'Tunde Bakare',
            'email': 'tunde@example.com',
            'guests': 3,
            'notes': 'Looking forward to the celebration.',
        })
        self.assertEqual(rsvp_res.status_code, 302)
        self.assertTrue(EventRSVP.objects.filter(email='tunde@example.com').exists())
