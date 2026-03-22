import json
from pathlib import Path
from datetime import datetime
from django.utils import timezone
from monitoring.models import ContentItem


def fetch_mock_content():
    """Load content from local mock_data.json."""
    mock_path = Path(__file__).resolve().parent.parent / 'mock_data.json'
    with open(mock_path, 'r') as f:
        items = json.load(f)
    return items


def fetch_newsapi_content(query='technology'):
    """Optional: Fetch from NewsAPI or another public API."""
    import requests
    API_KEY = 'YOUR_KEY'
    url = f'https://newsapi.org/v2/everything?q={query}&apiKey={API_KEY}'
    response = requests.get(url)
    data = response.json()
    results = []
    for article in data.get('articles', []):
        results.append({
            'title': article.get('title', ''),
            'body': article.get('description', '') or article.get('content', ''),
            'source': article.get('source', {}).get('name', 'newsapi'),
            'last_updated': article.get('publishedAt', timezone.now().isoformat()),
        })
    return results


def upsert_content_items(raw_items):
    """
    Insert or update ContentItems based on title+source uniqueness.
    Returns list of ContentItem instances (both new and updated).
    """
    content_items = []
    for item in raw_items:
        last_updated = item.get('last_updated')
        if isinstance(last_updated, str):
            last_updated = datetime.fromisoformat(last_updated.replace('Z', '+00:00'))

        obj, created = ContentItem.objects.update_or_create(
            title=item['title'],
            source=item['source'],
            defaults={
                'body': item.get('body', ''),
                'last_updated': last_updated,
            }
        )
        content_items.append(obj)
    return content_items