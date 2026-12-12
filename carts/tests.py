from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from carts.models import Cart
from main.models import Categories, Ingredient, Product


class CartAddTests(TestCase):
    def setUp(self):
        category = Categories.objects.create(name='Pizza', slug='pizza')
        self.cheese = Ingredient.objects.create(name='Cheese')
        self.tomato = Ingredient.objects.create(name='Tomato')
        self.product = Product.objects.create(
            name='Test pizza',
            slug='test-pizza',
            price=Decimal('10.00'),
            category=category,
        )
        self.product.ingredients.add(self.cheese, self.tomato)
        self.url = reverse('carts:cart_add', args=[self.product.slug])
        self.ajax_headers = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}

    def add_to_cart(self, quantity, size, ingredients):
        return self.client.post(
            self.url,
            {
                'quantity': str(quantity),
                'size': size,
                'ingredients': [str(ingredient.pk) for ingredient in ingredients],
            },
            **self.ajax_headers,
        )

    def test_guest_adds_selected_options_and_repeated_additions_increase_quantity(self):
        response = self.add_to_cart(2, Cart.Size.LARGE, [self.cheese, self.tomato])

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['total_quantity'], 2)
        self.assertEqual(response.json()['total_price'], '24.00')
        cart = Cart.objects.get()
        self.assertEqual(cart.quantity, 2)
        self.assertEqual(cart.size, Cart.Size.LARGE)
        self.assertEqual(cart.data, {'ingredients': ['Cheese', 'Tomato']})
        cart_html = ' '.join(response.json()['cart_html'].split())
        self.assertIn('Размер: Large', cart_html)
        self.assertIn('Состав: Cheese, Tomato', cart_html)
        self.assertIn('12.00 $ × 2 = 24.00 $', cart_html)

        response = self.add_to_cart(1, Cart.Size.LARGE, [self.tomato, self.cheese])

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(Cart.objects.get().quantity, 3)
        self.assertEqual(response.json()['total_quantity'], 3)
        self.assertEqual(response.json()['total_price'], '36.00')

    def test_different_ingredient_selections_are_separate_cart_items(self):
        self.add_to_cart(1, Cart.Size.MEDIUM, [self.cheese])
        response = self.add_to_cart(1, Cart.Size.MEDIUM, [self.tomato])

        self.assertEqual(Cart.objects.count(), 2)
        self.assertEqual(response.json()['total_quantity'], 2)
        self.assertIn('Состав: Cheese', response.json()['cart_html'])
        self.assertIn('Состав: Tomato', response.json()['cart_html'])

    def test_rejects_an_ingredient_that_does_not_belong_to_product(self):
        other_ingredient = Ingredient.objects.create(name='Pineapple')
        response = self.add_to_cart(1, Cart.Size.MEDIUM, [other_ingredient])

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())
        self.assertEqual(Cart.objects.count(), 0)

    def test_guest_can_remove_one_of_multiple_ingredient_variants(self):
        self.add_to_cart(1, Cart.Size.MEDIUM, [self.cheese])
        self.add_to_cart(1, Cart.Size.MEDIUM, [self.tomato])
        cart_to_remove = Cart.objects.get(data={'ingredients': ['Cheese']})

        response = self.client.post(
            reverse('carts:cart_remove', args=[cart_to_remove.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(Cart.objects.get().data, {'ingredients': ['Tomato']})
