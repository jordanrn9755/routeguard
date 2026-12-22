from django.urls import path
from routing.api.views import HealthView, GeocodeView, AnalyzeView, CorridorView
urlpatterns=[path('api/health/',HealthView.as_view()),path('api/geocode/',GeocodeView.as_view()),path('api/routes/analyze/',AnalyzeView.as_view()),path('api/weather/corridor/',CorridorView.as_view())]
