from django.contrib import admin
from .models import Payment, USSDSession, MobileMoneyProvider

@admin.register(MobileMoneyProvider)
class MobileMoneyProviderAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'slug', 'ussd_code', 'is_active', 'has_logo']
    list_filter = ['is_active', 'created_at']
    search_fields = ['display_name', 'slug']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('slug', 'display_name', 'ussd_code', 'is_active')
        }),
        ('Logo & Branding', {
            'fields': ('logo', 'fallback_bg_color', 'fallback_text_color', 'fallback_text')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_logo(self, obj):
        return bool(obj.logo)
    has_logo.boolean = True
    has_logo.short_description = 'Has Logo'

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_id', 'user', 'amount', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['payment_id', 'user__username', 'transaction_reference']
    readonly_fields = ['payment_id', 'created_at', 'updated_at']

@admin.register(USSDSession)
class USSDSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'phone_number', 'current_menu', 'is_active', 'last_activity']
    list_filter = ['is_active', 'current_menu', 'created_at']
    search_fields = ['session_id', 'phone_number']
