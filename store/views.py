import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseBadRequest
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db.models import Q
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
    {
        'name': 'Bàn phím cơ',
        'price': 450000,
        'image_url': 'https://images.unsplash.com/photo-1587829191301-b67e2b9b4cff?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Màn hình LCD 24 inch',
        'price': 2500000,
        'image_url': 'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Webcam Full HD',
        'price': 350000,
        'image_url': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Loa Bluetooth',
        'price': 680000,
        'image_url': 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Sạc nhanh 65W',
        'price': 350000,
        'image_url': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Cáp USB-C dài 2m',
        'price': 120000,
        'image_url': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Ốp lưng Silicon',
        'price': 85000,
        'image_url': 'https://images.unsplash.com/photo-1598286154412-52c5fc25f405?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Kính cường lực công thái',
        'price': 95000,
        'image_url': 'https://images.unsplash.com/photo-1587998336304-ddc8e36bb6a7?auto=format&fit=crop&w=600&q=80',
    },
    {
        'name': 'Quạt USB để bàn',
        'price': 120000,
        'image_url': 'https://images.unsplash.com/photo-1518894917744-330530dd7369?auto=format&fit=crop&w=600&q=80',
    },
]


def ensure_products():
    existing_names = set(Product.objects.values_list('name', flat=True))
    for item in DEFAULT_PRODUCTS:
        if item['name'] not in existing_names:
            Product.objects.create(**item)


@login_required
def product_list(request):
    ensure_products()
    query = request.GET.get('search', '').strip()
    
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query)
        ).order_by('name')
    else:
        products = Product.objects.all().order_by('name')
    
    return render(request, 'store/product_list.html', {
        'products': products,
        'search_query': query,
    })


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
