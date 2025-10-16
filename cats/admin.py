from django.contrib import admin

from .models import Cat


@admin.register(Cat)
class CatAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "breed", "years_of_experience", "salary", "created_at")
    list_filter = ("breed",)
    search_fields = ("name", "breed")
    ordering = ("-id",)

