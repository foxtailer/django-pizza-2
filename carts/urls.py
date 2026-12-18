from django.urls import path
from . import views

app_name = 'carts'

urlpatterns = [
    path('', views.user_cart, name='user_cart'),
    path('cart_add/<slug:product_slug>', views.cart_add, name='cart_add'),
    path('cart_remove/<int:cart_id>/', views.cart_remove, name='cart_remove'),
    path('cart_change/<int:cart_id>/', views.cart_change, name='cart_change'),
    path('order/', views.place_order, name='place_order'),
    path('order/receipt/', views.order_receipt, name='order_receipt'),
]
