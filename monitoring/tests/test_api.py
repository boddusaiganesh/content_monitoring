from django.test import TestCase
from rest_framework.test import APIClient
from monitoring.models import Keyword, ContentItem, Flag
from django.utils import timezone


class APIEndpointTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_keyword(self):
        response = self.client.post('/api/keywords/', {'name': 'django'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['name'], 'django')

    def test_create_duplicate_keyword(self):
        self.client.post('/api/keywords/', {'name': 'django'})
        response = self.client.post('/api/keywords/', {'name': 'django'})
        self.assertEqual(response.status_code, 400)

    def test_list_keywords(self):
        Keyword.objects.create(name='python')
        Keyword.objects.create(name='django')
        response = self.client.get('/api/keywords/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 2)

    def test_scan_endpoint(self):
        Keyword.objects.create(name='django')
        response = self.client.post('/api/scan/', {'source': 'mock'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('flags_created', response.data)

    def test_list_flags(self):
        response = self.client.get('/api/flags/')
        self.assertEqual(response.status_code, 200)

    def test_filter_flags_by_status(self):
        keyword = Keyword.objects.create(name='django')
        content = ContentItem.objects.create(
            title='Test',
            body='Test body',
            source='test',
            last_updated=timezone.now()
        )
        flag = Flag.objects.create(
            keyword=keyword,
            content_item=content,
            score=100,
            status=Flag.Status.PENDING,
            content_last_updated_snapshot=timezone.now()
        )
        
        response = self.client.get('/api/flags/?status=pending')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)

    def test_review_flag(self):
        keyword = Keyword.objects.create(name='django')
        content = ContentItem.objects.create(
            title='Test',
            body='Test body',
            source='test',
            last_updated=timezone.now()
        )
        flag = Flag.objects.create(
            keyword=keyword,
            content_item=content,
            score=100,
            status=Flag.Status.PENDING,
            content_last_updated_snapshot=timezone.now()
        )
        
        response = self.client.patch(f'/api/flags/{flag.id}/', {'status': 'irrelevant'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'irrelevant')

    def test_review_flag_invalid_status(self):
        keyword = Keyword.objects.create(name='django')
        content = ContentItem.objects.create(
            title='Test',
            body='Test body',
            source='test',
            last_updated=timezone.now()
        )
        flag = Flag.objects.create(
            keyword=keyword,
            content_item=content,
            score=100,
            status=Flag.Status.PENDING,
            content_last_updated_snapshot=timezone.now()
        )
        
        response = self.client.patch(f'/api/flags/{flag.id}/', {'status': 'invalid'})
        self.assertEqual(response.status_code, 400)