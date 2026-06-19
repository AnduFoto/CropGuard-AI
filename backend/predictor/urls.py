from django.urls import path
from .views import PredictDisease, PredictionHistoryView, ToggleImportantView, DeletePredictionView

urlpatterns = [
    path('predict/', PredictDisease.as_view(), name='predict'),
    path('history/', PredictionHistoryView.as_view(), name='history'),
    path('history/<int:pk>/toggle-important/', ToggleImportantView.as_view(), name='toggle-important'),
    path('history/<int:pk>/delete/', DeletePredictionView.as_view(), name='delete-prediction'),
]