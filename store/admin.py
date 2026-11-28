from django.contrib import admin
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin, GroupAdmin as BaseGroupAdmin
from django.utils import timezone
from datetime import timedelta
from .models import (
    Product, Cart, Wishlist, Order, OrderItem, Prescription,
    UserProfile, Invoice, HomeVisitRequest, OrderStatusHistory,
    StorePaymentSettings, Address, Store
)

# === DEVELOPER SUPERUSER PRIVILEGE GUARD FOR AUTH & USERS ===
# Shop Owner cannot manage Users, Groups, or Permissions. Only Developer superuser can.
try:
    admin.site.unregister(User)
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass

class SecureUserAdmin(BaseUserAdmin):
    def has_module_permission(self, request):
        return bool(request.user and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

    def has_add_permission(self, request):
        return bool(request.user and request.user.is_superuser)

    def has_change_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

class SecureGroupAdmin(BaseGroupAdmin):
    def has_module_permission(self, request):
        return bool(request.user and request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

    def has_add_permission(self, request):
        return bool(request.user and request.user.is_superuser)

    def has_change_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

admin.site.register(User, SecureUserAdmin)
admin.site.register(Group, SecureGroupAdmin)

class HomeVisitRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'preferred_date', 'status', 'created_at')
    list_filter = ('status', 'preferred_date', 'created_at')
    search_fields = ('name', 'phone', 'address')

admin.site.register(HomeVisitRequest, HomeVisitRequestAdmin)

class LowStockFilter(admin.SimpleListFilter):
    title = 'Stock Level'
    parameter_name = 'stock_level'

    def lookups(self, request, model_admin):
        return [
            ('out_of_stock', 'Out of Stock (0)'),
            ('low_stock', 'Low Stock (1-5)'),
            ('in_stock', 'In Stock (>5)'),
        ]

    def queryset(self, request, queryset):
        if self.value() == 'out_of_stock':
            return queryset.filter(stock_quantity=0)
        elif self.value() == 'low_stock':
            return queryset.filter(stock_quantity__gte=1, stock_quantity__lte=5)
        elif self.value() == 'in_stock':
            return queryset.filter(stock_quantity__gt=5)
        return queryset

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'brand', 'price', 'discount_percentage', 'stock_quantity', 'lens_type', 'wear_duration')
    list_filter = ('category', LowStockFilter, 'lens_type', 'wear_duration', 'frame_shape', 'frame_size', 'brand')
    search_fields = ('name', 'brand', 'frame_color')

admin.site.register(Product, ProductAdmin)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')

    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

admin.site.register(Prescription, PrescriptionAdmin)
admin.site.register(UserProfile)
admin.site.register(Cart)

class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'product')
    list_filter = ('user', 'product')

admin.site.register(Wishlist, WishlistAdmin)

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('created_at',)

class PendingUPIVerification24hFilter(admin.SimpleListFilter):
    title = 'UPI verification pending (>24h)'
    parameter_name = 'upi_pending_24h'

    def lookups(self, request, model_admin):
        return [('yes', 'Pending > 24 hours')]

    def queryset(self, request, queryset):
        if self.value() == 'yes':
            cutoff = timezone.now() - timedelta(hours=24)
            return queryset.filter(
                payment_method='UPI',
                payment_status='PENDING_VERIFICATION',
                created_at__lte=cutoff
            )
        return queryset

class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'total_amount', 'status', 'payment_method',
        'payment_status', 'utr_number', 'delivery_type', 'stock_restored', 'created_at'
    )
    list_filter = (
        'status', 'payment_method', 'payment_status',
        PendingUPIVerification24hFilter, 'delivery_type', 'stock_restored', 'created_at'
    )
    readonly_fields = ('stock_restored', 'payment_verified_by', 'payment_verified_at')
    inlines = [OrderStatusHistoryInline]
    actions = ['mark_as_paid']

    def has_delete_permission(self, request, obj=None):
        # Critical business record: only Developer superuser can delete
        return bool(request.user and request.user.is_superuser)

    @admin.action(description="Mark selected orders as Paid")
    def mark_as_paid(self, request, queryset):
        count = 0
        now = timezone.now()
        for order in queryset:
            order.payment_status = 'PAID'
            order.payment_verified_by = request.user
            order.payment_verified_at = now
            order.save()
            OrderStatusHistory.objects.create(
                order=order,
                status=order.status,
                notes=f"Payment marked as PAID by admin {request.user.username} at {now.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            count += 1
        self.message_user(request, f"{count} order(s) marked as PAID.")

class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'serial_number', 'order', 'created_at')
    readonly_fields = ('serial_number', 'order', 'pdf', 'created_at')

    def has_delete_permission(self, request, obj=None):
        # Critical financial record: only Developer superuser can delete
        return bool(request.user and request.user.is_superuser)

class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'notes', 'created_at')
    readonly_fields = ('created_at',)

    def has_delete_permission(self, request, obj=None):
        # Audit history: strictly non-deletable by Shop Owner
        return bool(request.user and request.user.is_superuser)

    def has_change_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price')

    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
admin.site.register(Invoice, InvoiceAdmin)
admin.site.register(OrderStatusHistory, OrderStatusHistoryAdmin)

class StorePaymentSettingsAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'upi_id', 'display_name', 'upi_enabled', 'updated_at')
    fields = ('upi_enabled', 'upi_id', 'display_name', 'qr_image', 'updated_at')
    readonly_fields = ('updated_at',)

    def has_add_permission(self, request):
        # Singleton: allow add only if no settings exist
        return not StorePaymentSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

admin.site.register(StorePaymentSettings, StorePaymentSettingsAdmin)

class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'mobile', 'city', 'pincode', 'is_default', 'created_at')
    list_filter = ('city', 'state', 'is_default')
    search_fields = ('full_name', 'mobile', 'street_address', 'pincode', 'user__username')

admin.site.register(Address, AddressAdmin)


class StoreAdmin(admin.ModelAdmin):
    list_display = ('name', 'area', 'status', 'is_pickup_point', 'is_visible', 'display_order')
    list_filter = ('status', 'is_visible', 'is_pickup_point', 'city')
    search_fields = ('name', 'area', 'pincode', 'address_line')

    def has_delete_permission(self, request, obj=None):
        # Owner cannot delete stores (only superuser can)
        return bool(request.user and request.user.is_superuser)

admin.site.register(Store, StoreAdmin)

