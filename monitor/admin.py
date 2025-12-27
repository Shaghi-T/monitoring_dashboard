from django.contrib import admin
from .models import APIEndpoint, APILog, Alert


@admin.register(APIEndpoint)
class APIEndpointAdmin(admin.ModelAdmin):
    list_display = ['name', 'url', 'is_active', 'check_interval']
    list_filter = ['is_active']
    search_fields = ['name', 'url']


@admin.register(APILog)
class APILogAdmin(admin.ModelAdmin):
    list_display = ['endpoint', 'status', 'status_code', 'response_time', 'checked_at']
    list_filter = ['status', 'endpoint']
    readonly_fields = ['endpoint', 'status', 'status_code', 'response_time', 'error_message', 'checked_at']


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['endpoint', 'level', 'message', 'is_read', 'created_at']
    list_filter = ['level', 'is_read']
