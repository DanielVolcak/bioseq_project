from django.urls import path

from . import views

urlpatterns = [
    path("", views.structure_list, name="structure_list"),
    path("<str:uniprot_id>/", views.structure_detail, name="structure_detail"),
]
