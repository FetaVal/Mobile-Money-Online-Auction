from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Item, Bid, Cart, CartItem, Review, TransactionLog, FraudAlert, Country, BidCooldown, BackgroundMedia, BlockedUser, UserReport

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'seller', 'category', 'current_price', 'status', 'end_time']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['view_count', 'bid_count', 'created_at', 'updated_at']

@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ['bidder', 'item', 'amount', 'bid_time', 'is_winning']
    list_filter = ['bid_time', 'is_winning']
    search_fields = ['bidder__username', 'item__title']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'updated_at']
    search_fields = ['user__username']

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'item', 'added_at']
    search_fields = ['cart__user__username', 'item__title']

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['reviewer', 'item', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['reviewer__username', 'item__title']

@admin.register(TransactionLog)
class TransactionLogAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'transaction_type', 'user', 'amount', 'timestamp']
    list_filter = ['transaction_type', 'payment_method', 'timestamp']
    search_fields = ['transaction_id', 'user__username']
    readonly_fields = ['transaction_id', 'timestamp', 'previous_hash', 'current_hash']

@admin.register(FraudAlert)
class FraudAlertAdmin(admin.ModelAdmin):
    list_display = ['user', 'alert_type', 'severity', 'is_resolved', 'created_at']
    list_filter = ['severity', 'is_resolved', 'created_at']
    search_fields = ['user__username', 'alert_type']

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['flag_emoji', 'name', 'code', 'currency', 'currency_symbol', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']

@admin.register(BidCooldown)
class BidCooldownAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'cooldown_type', 'is_active', 'expires_at', 'created_at']
    list_filter = ['cooldown_type', 'is_active', 'created_at']
    search_fields = ['user__username', 'item__title', 'reason']
    readonly_fields = ['created_at']
    list_select_related = ['user', 'item']

@admin.register(BackgroundMedia)
class BackgroundMediaAdmin(admin.ModelAdmin):
    list_display = ['slot', 'media_type', 'media_preview', 'is_active', 'uploaded_by', 'created_at']
    list_filter = ['slot', 'media_type', 'is_active']
    search_fields = ['slot']
    readonly_fields = ['media_preview', 'uploaded_by', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('slot', 'media_type', 'is_active')
        }),
        ('Media Files', {
            'fields': ('media_file', 'media_preview', 'poster_image')
        }),
        ('Overlay Settings', {
            'fields': ('overlay_color', 'overlay_opacity', 'form_opacity'),
            'description': 'Add a color overlay on top of the background media and control form box transparency'
        }),
        ('Metadata', {
            'fields': ('uploaded_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def media_preview(self, obj):
        if not obj.media_file:
            return '-'
        
        if obj.media_type == 'image':
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 200px; border-radius: 8px;" />',
                obj.media_file.url
            )
        else:
            poster_url = obj.poster_image.url if obj.poster_image else ''
            return format_html(
                '<video src="{}" {} style="max-width: 300px; max-height: 200px; border-radius: 8px;" controls></video>',
                obj.media_file.url,
                f'poster="{poster_url}"' if poster_url else ''
            )
    
    media_preview.short_description = 'Preview'
    
    def save_model(self, request, obj, form, change):
        if not obj.uploaded_by:
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(BlockedUser)
class BlockedUserAdmin(admin.ModelAdmin):
    list_display = ['blocker', 'blocked', 'created_at']
    list_filter = ['created_at']
    search_fields = ['blocker__username', 'blocked__username']
    readonly_fields = ['created_at']
    list_select_related = ['blocker', 'blocked']
    
@admin.register(UserReport)
class UserReportAdmin(admin.ModelAdmin):
    list_display = ['reporter', 'reported_user', 'report_type', 'status', 'created_at']
    list_filter = ['status', 'report_type', 'created_at']
    search_fields = ['reporter__username', 'reported_user__username', 'reason']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['reporter', 'reported_user', 'resolved_by']
    
    fieldsets = (
        ('Report Information', {
            'fields': ('reporter', 'reported_user', 'report_type', 'reason', 'evidence')
        }),
        ('Status & Resolution', {
            'fields': ('status', 'admin_notes', 'resolved_by', 'resolved_at')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if obj.status in ['resolved', 'dismissed'] and not obj.resolved_by:
            obj.resolved_by = request.user
            from django.utils import timezone
            obj.resolved_at = timezone.now()
        super().save_model(request, obj, form, change)
