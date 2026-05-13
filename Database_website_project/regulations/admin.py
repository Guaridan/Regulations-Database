from django.contrib import admin
from .models import Regulation
admin.site.site_header = "Regulations Management Panel"
admin.site.site_title = "Regulations Portal"
admin.site.index_title = "Welcome to the management system"
@admin.register(Regulation)
class RegulationAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "region",
        "country",
        "effective_date",
        "is_active",
        "created_at",
        "added_by",
    )
    list_filter = ("region", "country", "is_active")
    search_fields = ("title", "description")

from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "user", "action", "regulation_title")
    list_filter = ("action", "timestamp")
    search_fields = ("regulation_title", "user__username")
