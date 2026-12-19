from django.urls import path

from . import views

urlpatterns = [
    path("", views.history, name="history"),
    path("upload/", views.upload, name="dataset_upload"),
    path("<int:pk>/", views.dataset_detail, name="dataset_detail"),
    path("<int:pk>/download/", views.dataset_download, name="dataset_download"),
]
