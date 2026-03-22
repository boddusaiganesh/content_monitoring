from django.db import models


class Keyword(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.name = self.name.strip().lower()
        super().save(*args, **kwargs)


class ContentItem(models.Model):
    title = models.CharField(max_length=500)
    body = models.TextField()
    source = models.CharField(max_length=100)
    source_url = models.URLField(blank=True, null=True)
    last_updated = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['title', 'source'], name='unique_content_per_source')
        ]

    def __str__(self):
        return self.title


class Flag(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        RELEVANT = 'relevant', 'Relevant'
        IRRELEVANT = 'irrelevant', 'Irrelevant'

    keyword = models.ForeignKey(Keyword, on_delete=models.CASCADE, related_name='flags')
    content_item = models.ForeignKey(ContentItem, on_delete=models.CASCADE, related_name='flags')
    score = models.IntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    content_last_updated_snapshot = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['keyword', 'content_item'], name='unique_flag_per_keyword_content')
        ]

    def __str__(self):
        return f"{self.keyword.name} -> {self.content_item.title} ({self.status})"