from decimal import Decimal
from django.http import JsonResponse
from django.templatetags.static import static
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from shop.models import Product
from .cart import Cart
from .forms import CartAddProductForm


def is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddProductForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(product=product,
                  quantity=cd['quantity'],
                  update_quantity=cd['update'])

    if is_ajax(request):
        item = cart.cart[str(product.id)]
        image_url = product.image.url if product.image else static('img/no_image.png')
        return JsonResponse({
            'product_id': product.id,
            'name': product.name,
            'image': image_url,
            'unit_price': item['price'],
            'quantity': item['quantity'],
            'total_price': str(Decimal(item['price']) * item['quantity']),
            'cart_total': str(cart.get_total_price()),
            'cart_count': len(cart),
            'detail_url': product.get_absolute_url(),
            'remove_url': f"/cart/remove/{product.id}/",
        })
    return redirect('cart:cart_detail')


def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)

    if is_ajax(request):
        return JsonResponse({
            'cart_total': str(cart.get_total_price()),
            'cart_count': len(cart),
        })
    return redirect('cart:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/detail.html', {'cart': cart})

def cart_summary(request):
    cart = Cart(request)
    items = []
    for item in cart:
        product = item['product']
        image_url = product.image.url if product.image else static('img/no_image.png')
        items.append({
            'name': product.name,
            'image': image_url,
            'unit_price': str(item['price']),
            'quantity': item['quantity'],
            'total_price': str(item['total_price']),
            'remove_url': f"/cart/remove/{product.id}/",
        })
    return JsonResponse({
        'items': items,
        'cart_total': str(cart.get_total_price()),
        'cart_count': len(cart),
    })