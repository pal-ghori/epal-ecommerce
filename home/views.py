from django.http import request
from django.shortcuts import render

# Create your views here.


from .models import Category, Product, ContactMessage, CustomerProfile
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from .forms import RegisterForm, ProfileUpdateForm, CustomerProfileForm, DeliveryAddressForm, ReviewForm
from .models import UserActivity, Order, OrderItem, Product, DeliveryAddress, Review, WishlistItem, OrderStatusHistory, OrderNotification
from django.contrib.auth.decorators import login_required
from django.db.models.deletion import ProtectedError
from django.db.models import Avg, Count, Exists, OuterRef
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.core.paginator import Paginator


def home(request):

    categories = Category.objects.all()

    trending_products = Product.objects.filter(
    is_trending=True,
    is_available=True
).annotate(
    average_rating=Avg('reviews__rating'),
    total_reviews=Count('reviews'),
    is_wishlisted=Exists(
        WishlistItem.objects.filter(
            user_id=request.user.id,
            product_id=OuterRef('pk')
        )
    )
)

    upcoming_products = Product.objects.filter(
        is_upcoming=True
    )

    context = {
        'categories': categories,
        'trending_products': trending_products,
        'upcoming_products': upcoming_products,
    }

    return render(request, 'home/index.html', context)

class CustomLoginView(LoginView):
    template_name = 'home/login.html'
    redirect_authenticated_user = False


class CustomLogoutView(LogoutView):
    next_page = 'home'

def register(request):
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to epal!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'home/register.html', {'form': form})

@login_required
def shop(request):
    categories = Category.objects.all()

    products = Product.objects.filter(
        is_available=True
    ).annotate(
        average_rating=Avg('reviews__rating'),
        total_reviews=Count('reviews'),
        is_wishlisted=Exists(
            WishlistItem.objects.filter(
                user_id=request.user.id,
                product_id=OuterRef('pk')
    )
)
    )

    category_id = request.GET.get('category')

    if category_id:
        products = products.filter(category_id=category_id)

    context = {
        'categories': categories,
        'products': products,
    }

    return render(request, 'home/shop.html', context)

def about(request):
    return render(request, 'home/about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        messages.success(request, 'Your message has been sent successfully!')

        return redirect('contact')

    return render(request, 'home/contact.html')

@login_required
def account(request):
    return render(request, 'home/account.html')


@login_required
def update_profile(request):

    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        user_form = ProfileUpdateForm(
            request.POST,
            instance=request.user
        )

        profile_form = CustomerProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            user_form.save()
            profile_form.save()

            UserActivity.objects.create(
                user=request.user,
                activity_type='PROFILE_UPDATE',
                description='Customer updated their profile information.'
            )

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('account')

    else:

        user_form = ProfileUpdateForm(instance=request.user)
        profile_form = CustomerProfileForm(instance=profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }

    return render(request, 'home/edit_profile.html', context)   

@login_required
def my_addresses(request, address_id=None):

    addresses = DeliveryAddress.objects.filter(
        user=request.user
    ).order_by('-is_default', '-created_at')

    # Get address for editing, if requested
    if address_id:
        address_instance = get_object_or_404(
            DeliveryAddress,
            id=address_id,
            user=request.user
        )
    else:
        address_instance = None

    if request.method == 'POST':

        form = DeliveryAddressForm(
            request.POST,
            instance=address_instance
        )

        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user

            if address.is_default or not addresses.exists():
                DeliveryAddress.objects.filter(
                    user=request.user
                ).update(is_default=False)

                address.is_default = True

            address.save()

            return redirect('my_addresses')

    else:
        form = DeliveryAddressForm(instance=address_instance)

    context = {
        'addresses': addresses,
        'form': form,
        'editing_address': address_instance,
    }

    return render(
        request,
        'home/my_addresses.html',
        context
    )
    
@login_required
def delete_address(request, address_id):
    address = get_object_or_404(
        DeliveryAddress,
        id=address_id,
        user=request.user
    )

    if request.method == 'POST':
        try:
            address.delete()

            messages.success(
                request,
                'Address deleted successfully.'
            )

        except ProtectedError:
            messages.error(
                request,
                'This address cannot be deleted because it is linked to an existing order.'
            )

    return redirect('my_addresses')

@login_required
def set_default_address(request, address_id):
    if request.method == 'POST':
        address = get_object_or_404(
            DeliveryAddress,
            id=address_id,
            user=request.user
        )

        DeliveryAddress.objects.filter(
            user=request.user
        ).update(is_default=False)

        address.is_default = True
        address.save()

        messages.success(
            request,
            'Default address updated successfully.'
        )

    return redirect('my_addresses')

@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    context = {
        'orders': orders,
    }

    return render(
        request,
        'home/my_orders.html',
        context
    )

@login_required
def order_detail(request, order_number):

    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user
    )

    status_steps = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
    ]

    current_index = next(
        (
            index for index, (status, label) in enumerate(status_steps)
            if status == order.status
        ),
        -1
    )

    tracking_steps = []

    for index, (status, label) in enumerate(status_steps):
        tracking_steps.append({
            'label': label,
            'completed': current_index >= index,
            'current': current_index == index,
        })

    context = {
        'order': order,
        'tracking_steps': tracking_steps,
    }

    return render(
        request,
        'home/order_detail.html',
        context
    )

@login_required
def product_detail(request, product_id):

    product = get_object_or_404(
    Product.objects.annotate(
        is_wishlisted=Exists(
            WishlistItem.objects.filter(
                user_id=request.user.id,
                product_id=OuterRef('pk')
            )
        )
    ),
    id=product_id,
    is_available=True
)

    # Get all reviews for this product
    reviews = Review.objects.filter(
        product=product
    ).select_related('user')

    # Calculate average rating
    rating_data = reviews.aggregate(
        average_rating=Avg('rating'),
        total_reviews=Count('id')
    )

    # Check whether this customer has purchased this product
    has_purchased = OrderItem.objects.filter(
        order__user=request.user,
        product=product,
        order__status='DELIVERED'
    ).exists()

    # Check whether customer already reviewed this product
    existing_review = Review.objects.filter(
        product=product,
        user=request.user
    ).first()

    form = ReviewForm(instance=existing_review)

    if request.method == 'POST':

        if not has_purchased:
            messages.error(
                request,
                'You can review this product only after purchasing and receiving it.'
            )

        else:
            form = ReviewForm(
                request.POST,
                instance=existing_review
            )

            if form.is_valid():
                review = form.save(commit=False)
                review.product = product
                review.user = request.user
                review.save()

                messages.success(
                    request,
                    'Your review has been submitted successfully!'
                )

                return redirect(
                    'product_detail',
                    product_id=product.id
                )

    context = {
        'product': product,
        'reviews': reviews,
        'average_rating': rating_data['average_rating'],
        'total_reviews': rating_data['total_reviews'],
        'has_purchased': has_purchased,
        'existing_review': existing_review,
        'review_form': form,
    }

    return render(
        request,
        'home/product_detail.html',
        context
    )

@login_required
def add_to_cart(request, product_id):

    if request.method != 'POST':
        return redirect('product_detail', product_id=product_id)

    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    cart = request.session.get('cart', {})

    product_id = str(product.id)

    cart[product_id] = cart.get(product_id, 0) + 1

    request.session['cart'] = cart

    return redirect('cart')


@login_required
def cart(request):

    cart_items = request.session.get('cart', {})

    products = Product.objects.filter(
        id__in=cart_items.keys(),
        is_available=True
    )

    cart_products = []
    total_amount = 0

    for product in products:

        quantity = cart_items.get(str(product.id), 0)

        subtotal = product.price * quantity

        cart_products.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

        total_amount += subtotal

    context = {
        'cart_products': cart_products,
        'total_amount': total_amount,
    }

    return render(
        request,
        'home/cart.html',
        context
    )


@login_required
def update_cart(request, product_id):
    if request.method != 'POST':
        return redirect('cart')

    cart_items = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart_items:
        try:
            quantity = int(request.POST.get('quantity', 1))

            if quantity >= 1:
                cart_items[product_id] = quantity

        except (ValueError, TypeError):
            pass

        request.session['cart'] = cart_items

    return redirect('cart')


@login_required
def remove_from_cart(request, product_id):
    if request.method != 'POST':
        return redirect('cart')

    cart_items = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart_items:
        del cart_items[product_id]

    request.session['cart'] = cart_items

    return redirect('cart')

@login_required
def checkout(request):
    from django.db import transaction

    cart_items = request.session.get('cart', {})

    if not cart_items:
        return redirect('cart')

    products = Product.objects.filter(
        id__in=cart_items.keys(),
        is_available=True
    )

    cart_products = []
    total_amount = 0

    for product in products:
        quantity = cart_items.get(str(product.id), 0)

        if quantity < 1:
            continue

        subtotal = product.price * quantity

        cart_products.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

        total_amount += subtotal

    if not cart_products:
        return redirect('cart')

    # Get customer's saved addresses
    addresses = DeliveryAddress.objects.filter(
        user=request.user
    ).order_by('-is_default', '-created_at')

    default_address = addresses.filter(
        is_default=True
    ).first()

    form = DeliveryAddressForm()
    address = None
    
    selected_address_id = (
    str(default_address.id)
    if default_address
    else 'new'
)

    if request.method == 'POST':

        selected_address_id = request.POST.get(
            'selected_address_id'
        )

        # Customer wants to add a new address
        if selected_address_id == 'new' or not selected_address_id:

            form = DeliveryAddressForm(request.POST)

            if form.is_valid():
                with transaction.atomic():

                    address = form.save(commit=False)
                    address.user = request.user

                    if address.is_default or not addresses.exists():
                        DeliveryAddress.objects.filter(
                            user=request.user
                        ).update(is_default=False)

                        address.is_default = True

                    address.save()

        # Customer selected an existing saved address
        else:
            address = get_object_or_404(
                DeliveryAddress,
                id=selected_address_id,
                user=request.user
            )

        # Create order if an address was successfully selected
        if address is not None:

            with transaction.atomic():

                order = Order.objects.create(
                    user=request.user,
                    delivery_address=address,
                    total_amount=total_amount,
                )

                for item in cart_products:
                    OrderItem.objects.create(
                        order=order,
                        product=item['product'],
                        product_name=item['product'].name,
                        quantity=item['quantity'],
                        price=item['product'].price,
                    )

            request.session['cart'] = {}

            return redirect(
                'order_detail',
                order_number=order.order_number
            )

    context = {
        'form': form,
        'cart_products': cart_products,
        'total_amount': total_amount,
        'addresses': addresses,
        'default_address': default_address,
        'selected_address_id': selected_address_id,
    }

    return render(
        request,
        'home/checkout.html',
        context
    )
    
@login_required
def my_wishlist(request):
    wishlist_items = WishlistItem.objects.filter(
        user=request.user
    ).select_related('product')

    context = {
        'wishlist_items': wishlist_items,
    }

    return render(
        request,
        'home/wishlist.html',
        context
    )

@login_required
def remove_from_wishlist(request, product_id):
    if request.method == 'POST':
        WishlistItem.objects.filter(
            user=request.user,
            product_id=product_id
        ).delete()

        messages.success(
            request,
            'Product removed from your wishlist.'
        )

    return redirect('my_wishlist')

@login_required
def add_to_wishlist(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(
            Product,
            id=product_id,
            is_available=True
        )

        wishlist_item, created = WishlistItem.objects.get_or_create(
            user=request.user,
            product=product
        )

        if created:
            messages.success(
                request,
                'Product added to your wishlist!'
            )
        else:
            messages.info(
                request,
                'This product is already in your wishlist.'
            )

    return redirect(
        'product_detail',
        product_id=product_id
    )

@login_required
def my_notifications(request):

    notifications = OrderNotification.objects.filter(
        user=request.user
    ).select_related('order')

    context = {
        'notifications': notifications,
    }

    return render(
        request,
        'home/notifications.html',
        context
    )

@login_required
def mark_notification_read(request, notification_id):

    if request.method == 'POST':

        notification = get_object_or_404(
            OrderNotification,
            id=notification_id,
            user=request.user
        )

        notification.is_read = True
        notification.save(update_fields=['is_read'])

    return redirect('my_notifications')

@staff_member_required
def admin_orders(request):

    orders = Order.objects.select_related(
        'user',
        'delivery_address'
    ).order_by('-created_at')

    # Search orders
    search_query = request.GET.get('search', '')

    if search_query:
        orders = orders.filter(
            Q(order_number__icontains=search_query) |
            Q(user__username__icontains=search_query)
        )

    # Filter by status
    status_filter = request.GET.get('status', '')

    if status_filter:
        orders = orders.filter(status=status_filter)

        paginator = Paginator(orders, 10)
        page_number = request.GET.get('page')
        orders = paginator.get_page(page_number)
    
    # Dashboard statistics
    context = {
        'orders': orders,
        'search_query': search_query,
        'status_filter': status_filter,

        'status_choices': Order.STATUS_CHOICES,
        'statistics': [
            ('Total Orders', Order.objects.count()),
            ('Pending', Order.objects.filter(status='PENDING').count()),
            ('Confirmed', Order.objects.filter(status='CONFIRMED').count()),
            ('Shipped', Order.objects.filter(status='SHIPPED').count()),
            ('Delivered', Order.objects.filter(status='DELIVERED').count()),
            ('Cancelled', Order.objects.filter(status='CANCELLED').count()),
],
    }

    return render(
        request,
        'home/admin_orders.html',
        context
    )

@staff_member_required
def admin_order_detail(request, order_number):

    order = get_object_or_404(
        Order.objects.select_related(
            'user',
            'delivery_address'
        ).prefetch_related(
            'items',
            'status_history'
        ),
        order_number=order_number
    )

    context = {
        'order': order,
        'order_items': order.items.all(),
        'status_history': order.status_history.all(),
        'status_choices': Order.STATUS_CHOICES,
    }

    return render(
        request,
        'home/admin_order_detail.html',
        context
    )