"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from home import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
    'admin/orders/',
    views.admin_orders,
    name='admin_orders'
),
    path(
    'admin/orders/<str:order_number>/',
    views.admin_order_detail,
    name='admin_order_detail'
),
    path('', views.home, name='home'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('register/', views.register, name='register'),
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),
    path('shop/', views.shop, name='shop'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('account/', views.account, name='account'),
    path('account/edit/', views.update_profile, name='update_profile'),
    path(
    'account/addresses/',
    views.my_addresses,
    name='my_addresses'
),
    path(
    'account/addresses/edit/<int:address_id>/',
    views.my_addresses,
    name='edit_address'
),
    path(
    'account/addresses/delete/<int:address_id>/',
    views.delete_address,
    name='delete_address'
),
    path(
    'account/addresses/default/<int:address_id>/',
    views.set_default_address,
    name='set_default_address'
),
    path(
    'product/<int:product_id>/',
    views.product_detail,
    name='product_detail'
),
    path('account/orders/', views.my_orders, name='my_orders'),
    path(
    'account/orders/<str:order_number>/',
    views.order_detail,
    name='order_detail'
),
    path(
    'cart/',
    views.cart,
    name='cart'
),

    path(
    'cart/add/<int:product_id>/',
    views.add_to_cart,
    name='add_to_cart'
),
    path(
    'cart/update/<int:product_id>/',
    views.update_cart,
    name='update_cart'
),

    path(
    'cart/remove/<int:product_id>/',
    views.remove_from_cart,
    name='remove_from_cart'
),
    path('checkout/', views.checkout, name='checkout'),
    path(
    'account/wishlist/',
    views.my_wishlist,
    name='my_wishlist'
),
    path(
    'account/wishlist/remove/<int:product_id>/',
    views.remove_from_wishlist,
    name='remove_from_wishlist'
),
    path(
    'account/wishlist/add/<int:product_id>/',
    views.add_to_wishlist,
    name='add_to_wishlist'
),
    path(
    'account/notifications/',
    views.my_notifications,
    name='my_notifications'
),
    path(
    'account/notifications/read/<int:notification_id>/',
    views.mark_notification_read,
    name='mark_notification_read'
),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )