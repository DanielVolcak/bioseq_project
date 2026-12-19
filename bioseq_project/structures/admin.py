from django.contrib import admin

from .models import Structure, StructureLookup


@admin.register(Structure)
class StructureAdmin(admin.ModelAdmin):
    list_display = ("uniprot_id", "entry_id", "mean_plddt", "fetched_at")


@admin.register(StructureLookup)
class StructureLookupAdmin(admin.ModelAdmin):
    list_display = ("uniprot_id", "from_cache", "created")
