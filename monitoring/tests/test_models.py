from django.test import TestCase
from django.db import IntegrityError
from monitoring.models import Keyword, ContentItem, Flag


class KeywordModelTest(TestCase):
    def test_keyword_unique_constraint(self):
        Keyword.objects.create(name='django')
        with self.assertRaises(IntegrityError):
            Keyword.objects.create(name='django')

    def test_keyword_lowercase_normalization(self):
        keyword = Keyword.objects.create(name='Django')
        self.assertEqual(keyword.name, 'django')


class ContentItemModelTest(TestCase):
    def test_content_item_unique_constraint(self):
        from django.utils import timezone
        ContentItem.objects.create(
            title='Test Title',
            body='Test body',
            source='test',
            last_updated=timezone.now()
        )
        with self.assertRaises(IntegrityError):
            ContentItem.objects.create(
                title='Test Title',
                body='Different body',
                source='test',
                last_updated=timezone.now()
            )


class FlagModelTest(TestCase):
    def test_flag_unique_constraint(self):
        from django.utils import timezone
        keyword = Keyword.objects.create(name='django')
        content = ContentItem.objects.create(
            title='Test',
            body='Test body',
            source='test',
            last_updated=timezone.now()
        )
        Flag.objects.create(
            keyword=keyword,
            content_item=content,
            score=100,
            status=Flag.Status.PENDING,
            content_last_updated_snapshot=timezone.now()
        )
        with self.assertRaises(IntegrityError):
            Flag.objects.create(
                keyword=keyword,
                content_item=content,
                score=100,
                status=Flag.Status.PENDING,
                content_last_updated_snapshot=timezone.now()
            )

    def test_flag_default_status(self):
        from django.utils import timezone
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
            content_last_updated_snapshot=timezone.now()
        )
        self.assertEqual(flag.status, Flag.Status.PENDING)