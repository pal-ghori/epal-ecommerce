from django.contrib import admin

from .models import (
    Category,
    Product,
    ContactMessage,
    CustomerProfile,
    UserActivity,
    Order,
    OrderItem,
    Review,
    WishlistItem,
    OrderStatusHistory,
    OrderNotification
)
from django.utils import timezone

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_email', 'phone', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone')
    readonly_fields = ('created_at', 'updated_at')

    def get_email(self, obj):
        return obj.user.email

    get_email.short_description = 'Email'


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'description', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__username', 'description')
    readonly_fields = ('user', 'activity_type', 'description', 'created_at')
    ordering = ('-created_at',)


admin.site.register(Category)
admin.site.register(Product)
admin.site.register(ContactMessage)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    can_delete = False

    readonly_fields = (
        'previous_status',
        'new_status',
        'changed_by',
        'note',
        'created_at',
    )

    fields = (
        'previous_status',
        'new_status',
        'changed_by',
        'note',
        'created_at',
    )

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'user',
        'status',
        'total_amount',
        'created_at',
        'courier_name',
        'tracking_number',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'order_number',
        'user__username',
    )

    readonly_fields = (
        'order_number',
        'created_at',
        'updated_at',
    )

    inlines = [
    OrderItemInline,
    OrderStatusHistoryInline,
]    

    def save_model(self, request, obj, form, change):

        previous_status = None

        if change:
            old_order = Order.objects.get(pk=obj.pk)
            previous_status = old_order.status

        now = timezone.now()

        if obj.status != previous_status:

            if obj.status == 'CONFIRMED':
                obj.confirmed_at = now

            elif obj.status == 'PROCESSING':
                obj.processing_at = now

            elif obj.status == 'SHIPPED':
                obj.shipped_at = now

            elif obj.status == 'DELIVERED':
                obj.delivered_at = now

        super().save_model(request, obj, form, change)

        if obj.status != previous_status:

            OrderStatusHistory.objects.create(
                order=obj,
                previous_status=previous_status or '',
                new_status=obj.status,
                changed_by=request.user,
                note=(
                    obj.cancellation_reason
                    if obj.status == 'CANCELLED'
                    else ''
                )
            )

            status_messages = {
                'CONFIRMED': 'Your order has been confirmed!',
                'PROCESSING': 'Your order is now being processed.',
                'SHIPPED': 'Great news! Your order has been shipped.',
                'DELIVERED': 'Your order has been delivered successfully!',
                'CANCELLED': 'Your order has been cancelled.',
            }

            message = status_messages.get(obj.status)

            if message:
                OrderNotification.objects.create(
                    user=obj.user,
                    order=obj,
                    message=message
                )

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'user',
        'rating',
        'created_at',
    )

    list_filter = (
        'rating',
        'created_at',
    )

    search_fields = (
        'product__name',
        'user__username',
        'comment',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )
    
@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    search_fields = ('user__username', 'product__name')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)