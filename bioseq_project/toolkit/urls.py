from django.urls import path

from . import views

urlpatterns = [
    path("", views.tool_list, name="tool_list"),
    path("<slug:tool_id>/", views.tool_run, name="tool_run"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
]
