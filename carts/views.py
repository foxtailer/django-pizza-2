from django.contrib import messages
from django.db.models import F
from django.http import HttpResponseRedirect
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Cart
from main.models import Product


def user_cart(request):
    return redirect('main:main')


def _user_cart_queryset(request):
    carts = Cart.objects.select_related('product')
    if request.user.is_authenticated:
        return carts.filter(user=request.user)

    session_key = request.session.session_key
    if not session_key:
        return carts.none()
    return carts.filter(user__isnull=True, session_key=session_key)


@require_POST
def cart_add(request, product_slug):
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    product = get_object_or_404(Product, slug=product_slug)

    def invalid_request(message, status=400):
        if is_ajax:
            return JsonResponse({'error': message}, status=status)
        messages.error(request, message)
        return HttpResponseRedirect(
            request.META.get('HTTP_REFERER') or reverse('main:main')
        )

    try:
        quantity = int(request.POST.get('quantity', ''))
    except (TypeError, ValueError):
        return invalid_request('Количество товара указано неверно.')
    if not 1 <= quantity <= 100:
        return invalid_request('Количество должно быть от 1 до 100.')

    size = request.POST.get('size')
    if size not in Cart.Size.values:
        return invalid_request('Выбран неверный размер товара.')

    ingredient_ids = request.POST.getlist('ingredients')
    if any(not ingredient_id.isdecimal() for ingredient_id in ingredient_ids):
        return invalid_request('Выбран неверный состав товара.')

    ingredient_ids = list(dict.fromkeys(ingredient_ids))
    available_ingredients = product.ingredients.filter(pk__in=ingredient_ids)
    if available_ingredients.count() != len(ingredient_ids):
        return invalid_request('Выбранный состав не относится к этому товару.')

    data = {
        'ingredients': list(
            available_ingredients.order_by('pk').values_list('name', flat=True)
        )
    }

    if request.user.is_authenticated:
        owner = {'user': request.user, 'session_key': None}
    else:
        if not request.session.session_key:
            request.session.create()
        owner = {'user': None, 'session_key': request.session.session_key}

    cart, created = Cart.objects.get_or_create(
        **owner,
        product=product,
        size=size,
        data=data,
        defaults={'quantity': quantity},
    )
    if not created:
        Cart.objects.filter(pk=cart.pk).update(quantity=F('quantity') + quantity)
        cart.refresh_from_db()

    carts = _user_cart_queryset(request)
    if is_ajax:
        cart_html = render_to_string(
            'carts/cart.html',
            {'carts': carts},
            request=request,
        )
        return JsonResponse({
            'cart_html': cart_html,
            'total_quantity': carts.total_quantity(),
            'total_price': f'{carts.total_price():.2f}',
        })

    return HttpResponseRedirect(
        request.META.get('HTTP_REFERER') or reverse('main:main')
    )


@require_POST
def cart_remove(request, cart_id):
    _user_cart_queryset(request).filter(pk=cart_id).delete()
    return HttpResponseRedirect(
        request.META.get('HTTP_REFERER') or reverse('main:main')
    )

def cart_change(request, product_slug):
    ...