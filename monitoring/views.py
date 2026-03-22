from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone

from .models import Keyword, Flag
from .serializers import (
    KeywordSerializer, FlagSerializer, FlagReviewSerializer, ScanSerializer
)
from .services.scanner import run_scan


class KeywordListCreateView(generics.ListCreateAPIView):
    """POST /keywords/ — create a keyword. GET /keywords/ — list all."""
    queryset = Keyword.objects.all()
    serializer_class = KeywordSerializer


class ScanView(APIView):
    """POST /scan/ — triggers a scan."""
    def post(self, request):
        serializer = ScanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        source = serializer.validated_data.get('source', 'mock')
        result = run_scan(source=source)
        return Response(result, status=status.HTTP_200_OK)


class FlagListView(generics.ListAPIView):
    """GET /flags/ — list all flags with optional filters."""
    serializer_class = FlagSerializer

    def get_queryset(self):
        qs = Flag.objects.select_related('keyword', 'content_item').all()
        status_filter = self.request.query_params.get('status')
        keyword_filter = self.request.query_params.get('keyword')
        if status_filter:
            qs = qs.filter(status=status_filter)
        if keyword_filter:
            qs = qs.filter(keyword__name__icontains=keyword_filter)
        return qs.order_by('-created_at')


class FlagReviewView(generics.UpdateAPIView):
    """PATCH /flags/{id}/ — update review status."""
    queryset = Flag.objects.all()
    serializer_class = FlagReviewSerializer

    def perform_update(self, serializer):
        new_status = serializer.validated_data.get('status')
        update_fields = {'status': new_status}
        if new_status in [Flag.Status.RELEVANT, Flag.Status.IRRELEVANT]:
            update_fields['reviewed_at'] = timezone.now()
        if new_status == Flag.Status.IRRELEVANT:
            update_fields['content_last_updated_snapshot'] = serializer.instance.content_item.last_updated
        serializer.save(**update_fields)