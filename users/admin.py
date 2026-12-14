from django.contrib.auth.admin import UserAdmin
from django.contrib import admin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Shelf profile", {"fields": ("bio", "reading_goal")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Shelf profile", {"fields": ("bio", "reading_goal")}),
    )