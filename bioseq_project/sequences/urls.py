from django.urls import path

from . import views

urlpatterns = [
    path('input/', views.sequence_input, name='sequence_input'),
]
