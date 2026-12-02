from django.contrib import admin
from .models import HealthReview
@admin.register(HealthReview)
class HealthReviewAdmin(admin.ModelAdmin):
    list_display=("id","user","created_at","age")
    readonly_fields=("created_at",)
