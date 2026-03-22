from rest_framework import serializers
from .models import Keyword, ContentItem, Flag


class KeywordSerializer(serializers.ModelSerializer):
    class Meta:
        model = Keyword
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_name(self, value):
        return value.strip().lower()


class ContentItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentItem
        fields = ['id', 'title', 'body', 'source', 'last_updated', 'created_at']


class FlagSerializer(serializers.ModelSerializer):
    keyword = serializers.StringRelatedField()
    content_item = ContentItemSerializer(read_only=True)

    class Meta:
        model = Flag
        fields = ['id', 'keyword', 'content_item', 'score', 'status', 'reviewed_at', 'created_at']


class FlagReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flag
        fields = ['status']

    def validate_status(self, value):
        if value not in [Flag.Status.PENDING, Flag.Status.RELEVANT, Flag.Status.IRRELEVANT]:
            raise serializers.ValidationError("Invalid status.")
        return value


class ScanSerializer(serializers.Serializer):
    source = serializers.CharField(required=False, default='mock')