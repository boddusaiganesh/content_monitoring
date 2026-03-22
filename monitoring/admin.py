from django.contrib import admin
from .models import Keyword, ContentItem, Flag


@admin.register(Keyword)
class KeywordAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')


@admin.register(ContentItem)
class ContentItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'source', 'last_updated')


@admin.register(Flag)
class FlagAdmin(admin.ModelAdmin):
    list_display = ('id', 'keyword', 'content_item', 'score', 'status', 'reviewed_at')
    list_filter = ('status',)