import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseBadRequest
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .models import Product, Order, OrderItem


DEFAULT_PRODUCTS = [
    {
        'name': 'Áo thun Học viên',
        'price': 150000,
        'image_url': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=600&q=80',  
    },
    {
        'name': 'Giày thể thao',
        'price': 320000,
        'image_url': 'https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=600&q=80',  
    },
    {
        'name': 'Balo laptop',
        'price': 450000,
        'image_url': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80',  
    },
    {
        'name': 'Tai nghe Bluetooth',
        'price': 220000,
        'image_url': 'https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=600&q=80', 
    },
    {
        'name': 'Điện thoại thông minh',
        'price': 5000000,
        'image_url': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Máy tính bảng',
        'price': 3000000,
        'image_url': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Chuột máy tính',
        'price': 150000,
        'image_url': 'https://images.unsplash.com/photo-1527814050087-3793815479db?auto=format&fit=crop&w=600&q=80',
    },
    
]


def ensure_products():
    if Product.objects.count() == 0:
        for item in DEFAULT_PRODUCTS:
            Product.objects.create(**item)


@login_required
def product_list(request):
    ensure_products()
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})


@login_required
def cart_view(request):
    if request.method == 'POST':
        cart_data = request.POST.get('cart_data')
        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if not cart_data or not customer_name or not phone or not address:
            return HttpResponseBadRequest('Vui lòng điền đầy đủ thông tin và có sản phẩm trong giỏ hàng.')

        try:
            cart_items = json.loads(cart_data)
        except json.JSONDecodeError:
            return HttpResponseBadRequest('Dữ liệu giỏ hàng không hợp lệ.')

        if not cart_items:
            return HttpResponseBadRequest('Giỏ hàng trống.')

        order = Order.objects.create(
            user=request.user,
            customer_name=customer_name,
            phone=phone,
            address=address,
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product_name=item.get('name', 'Sản phẩm'),
                unit_price=item.get('price', 0),
                quantity=item.get('quantity', 1),
            )

        return render(request, 'store/order_success.html', {'order': order, 'items': order.items.all()})

    return render(request, 'store/cart.html')


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, 'store/order_detail.html', {'order': order, 'items': order.items.all()})


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tài khoản đã được tạo thành công! Bạn có thể đăng nhập.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def order_success(request):
    return redirect('product_list')
