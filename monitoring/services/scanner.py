from django.utils import timezone
from monitoring.models import Keyword, ContentItem, Flag
from monitoring.services.content_fetcher import (
    fetch_mock_content, upsert_content_items
)
from monitoring.services.matcher import compute_score


def run_scan(source='mock'):
    """
    Full scan pipeline:
    1. Fetch content from chosen source
    2. Upsert into ContentItem table
    3. For each keyword × content_item pair, compute score
    4. Create or update flags, respecting suppression rules
    Returns summary dict.
    """
    if source == 'mock':
        raw_items = fetch_mock_content()
    else:
        raw_items = fetch_mock_content()

    content_items = upsert_content_items(raw_items)

    keywords = Keyword.objects.all()

    flags_created = 0
    flags_updated = 0
    flags_skipped = 0

    for keyword in keywords:
        for content_item in content_items:
            score = compute_score(keyword.name, content_item.title, content_item.body)

            if score == 0:
                continue

            existing_flag = Flag.objects.filter(
                keyword=keyword,
                content_item=content_item
            ).first()

            if existing_flag is None:
                Flag.objects.create(
                    keyword=keyword,
                    content_item=content_item,
                    score=score,
                    status=Flag.Status.PENDING,
                    content_last_updated_snapshot=content_item.last_updated,
                )
                flags_created += 1

            elif existing_flag.status == Flag.Status.IRRELEVANT:
                if content_item.last_updated > existing_flag.content_last_updated_snapshot:
                    existing_flag.score = score
                    existing_flag.status = Flag.Status.PENDING
                    existing_flag.reviewed_at = None
                    existing_flag.content_last_updated_snapshot = content_item.last_updated
                    existing_flag.save()
                    flags_updated += 1
                else:
                    flags_skipped += 1

            else:
                if existing_flag.score != score:
                    existing_flag.score = score
                    existing_flag.content_last_updated_snapshot = content_item.last_updated
                    existing_flag.save()
                    flags_updated += 1
                else:
                    flags_skipped += 1

    return {
        'content_items_processed': len(content_items),
        'keywords_checked': keywords.count(),
        'flags_created': flags_created,
        'flags_updated': flags_updated,
        'flags_skipped': flags_skipped,
    }