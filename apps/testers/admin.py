import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import TesterSignup


@admin.action(description="Export selected as CSV")
def export_as_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="tester_signups.csv"'
    writer = csv.writer(response)
    writer.writerow(["name", "whatsapp", "platform", "email", "created_at"])
    for tester in queryset:
        writer.writerow([tester.name, tester.whatsapp, tester.platform, tester.email, tester.created_at])
    return response


@admin.action(description="Export Android emails only (for Play Console)")
def export_android_emails_as_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="android_tester_emails.csv"'
    writer = csv.writer(response)
    writer.writerow(["email"])
    for tester in queryset.filter(platform=TesterSignup.Platform.ANDROID).exclude(email=""):
        writer.writerow([tester.email])
    return response


@admin.register(TesterSignup)
class TesterSignupAdmin(admin.ModelAdmin):
    list_display = ("name", "whatsapp", "platform", "email", "created_at")
    list_filter = ("platform", "created_at")
    search_fields = ("name", "whatsapp", "email")
    date_hierarchy = "created_at"
    actions = [export_as_csv, export_android_emails_as_csv]