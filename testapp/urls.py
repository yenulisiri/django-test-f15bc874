from django.urls import path
from . import views

urlpatterns = [
    path('calculator/', views.CalculatorAPIView.as_view(), name='calculator'),
]