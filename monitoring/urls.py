from django.urls import path
from . import views

urlpatterns = [
    path('keywords/', views.KeywordListCreateView.as_view(), name='keyword-list-create'),
    path('scan/', views.ScanView.as_view(), name='scan'),
    path('flags/', views.FlagListView.as_view(), name='flag-list'),
    path('flags/<int:pk>/', views.FlagReviewView.as_view(), name='flag-review'),
]