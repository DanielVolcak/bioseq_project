from django.contrib import admin

from .models import Dataset, Job


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "format", "source", "n_records", "created")
    list_filter = ("format", "source")


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("id", "tool_id", "status", "created", "finished")
    list_filter = ("status", "tool_id")
