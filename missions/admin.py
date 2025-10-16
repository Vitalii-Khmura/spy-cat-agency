from django.contrib import admin

from .models import Mission, Target


class TargetInline(admin.TabularInline):
    model = Target
    extra = 0


@admin.register(Mission)
class MissionAdmin(admin.ModelAdmin):
    list_display = ("id", "cat", "is_complete", "created_at")
    list_filter = ("is_complete",)
    inlines = [TargetInline]
    ordering = ("-id",)


@admin.register(Target)
class TargetAdmin(admin.ModelAdmin):
    list_display = ("id", "mission", "name", "country", "is_complete", "completed_at")
    list_filter = ("is_complete", "country")
    search_fields = ("name", "country")
    ordering = ("-id",)

