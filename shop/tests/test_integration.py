from django.test import TestCase
from django.contrib.auth.models import User
from shop.models import Category, Product, Order, OrderItem


class OrderFlowTests(TestCase):
    """Интеграционный тест: полный цикл оформления заказа."""

    def setUp(self):
        self.user = User.objects.create_user(username="buyer", password="TestPass123!")
        self.category = Category.objects.create(name="зерновой")
        self.product = Product.objects.create(
            name="Эфиопия Сидамо", type="зерновой", volume=250,
            price=890, stock=12, roast="светлая", category=self.category,
        )

    def test_full_order_cycle(self):
        self.client.login(username="buyer", password="TestPass123!")

        self.client.get(f"/cart/add/{self.product.id}/")
        self.assertEqual(self.client.session["cart"][str(self.product.id)], 1)

        response = self.client.post("/checkout/", {
            "name": "Иван Иванов",
            "address": "Москва, ул. Ленина, 1",
            "phone": "89991234567",
        })
        self.assertEqual(response.status_code, 302)

        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.customer_name, "Иван Иванов")
        self.assertEqual(order.phone, "89991234567")
        self.assertEqual(order.total, 890)

        self.assertEqual(OrderItem.objects.count(), 1)
        item = OrderItem.objects.first()
        self.assertEqual(item.product, self.product)
        self.assertEqual(item.quantity, 1)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 11)

        self.assertEqual(self.client.session["cart"], {})

    def test_checkout_insufficient_stock(self):
        self.product.stock = 0
        self.product.save()

        self.client.login(username="buyer", password="TestPass123!")
        self.client.get(f"/cart/add/{self.product.id}/")

        self.assertEqual(self.client.session.get("cart", {}), {})
        self.assertEqual(Order.objects.count(), 0)
        