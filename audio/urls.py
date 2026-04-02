from django.urls import path
from .views import AudioCleanView

urlpatterns = [
    path('clean/', AudioCleanView.as_view(), name='audio-clean'),
]