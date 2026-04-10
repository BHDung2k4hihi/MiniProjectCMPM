const productList = [
    {% for product in products %}
    {
        id: {{ product.id }},
        name: "{{ product.name|escapejs }}",
        price: {{ product.price }},
        image_url: "{{ product.image_url|escapejs }}",
    }{% if not forloop.last %},{% endif %}
    {% endfor %}
];

function getCart() {
    return JSON.parse(localStorage.getItem('cart_items') || '[]');
}

function saveCart(cart) {
    localStorage.setItem('cart_items', JSON.stringify(cart));
    renderCartCount();
}

function renderCartCount() {
    const cart = getCart();
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    document.getElementById('cartCount').textContent = count;
}

function addToCart(index) {
    const item = productList[index];
    const cart = getCart();
    const existing = cart.find((entry) => entry.id === item.id);

    if (existing) {
        existing.quantity += 1;
    } else {
        cart.push({ ...item, quantity: 1 });
    }

    saveCart(cart);
    alert(`Đã thêm ${item.name} vào giỏ hàng`);
}

renderCartCount();