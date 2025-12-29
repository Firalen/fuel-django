from django.urls import path
from . import views

urlpatterns = [
    path('route/', views.RouteOptimizationView.as_view(), name='route-optimization'),
]

