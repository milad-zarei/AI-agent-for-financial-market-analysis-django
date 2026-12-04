from django.contrib import admin
from .models import Bulletin
@admin.register(Bulletin)
class BulletinAdmin(admin.ModelAdmin):
    list_display = ("post_id", "published_at", "created_at")
    search_fields = ("source_text", "post_id")
    readonly_fields = ("created_at",)
