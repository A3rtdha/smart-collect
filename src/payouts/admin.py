from django.contrib import admin

from payouts.models import PayoutRequest


@admin.register(PayoutRequest)
class PayoutRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "amount", "currency", "status", "recipient_name", "created_at")
    list_filter = ("status", "currency", "created_at")
    search_fields = ("recipient_name", "recipient_account")
    readonly_fields = ("created_at", "updated_at", "processed_at")

