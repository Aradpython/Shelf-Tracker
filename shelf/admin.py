from django.contrib import admin
from .models import ShelfEntry


@admin.register(ShelfEntry)
class ShelfEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "status", "rating", "finished_at")
    list_filter = ("status",)
    search_fields = ("book__title", "user__username")
