from django import template

from carts.models import Cart


register = template.Library()


@register.simple_tag()
def user_carts(request):
    carts = Cart.objects.select_related('product')
    if request.user.is_authenticated:
        return carts.filter(user=request.user)

    session_key = request.session.session_key
    if not session_key:
        return carts.none()
    return carts.filter(user__isnull=True, session_key=session_key)
