from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from shop.models import Category, Product


class ViewTests(TestCase):
    """Тесты представлений: статусы, редиректы, доступы, фильтры."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="user1", password="TestPass123!")
        self.admin = User.objects.create_superuser(
            username="admin1", email="a@a.com", password="AdminPass123!"
        )
        self.category = Category.objects.create(name="зерновой")
        self.product = Product.objects.create(
            name="Эфиопия Сидамо", type="зерновой", volume=250,
            price=890, stock=12, roast="светлая", category=self.category,
        )

    def test_product_list_status_200(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Эфиопия Сидамо")

    def test_filter_by_type(self):
        Product.objects.create(
            name="Молотый Бразилия", type="молотый", volume=250,
            price=620, stock=15, roast="средняя", category=self.category,
        )
        response = self.client.get(reverse("product_list"), {"type": "зерновой"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Эфиопия Сидамо")
        self.assertNotContains(response, "Молотый Бразилия")

    def test_filter_by_max_price(self):
        response = self.client.get(reverse("product_list"), {"max_price": "1000"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Эфиопия Сидамо")

    def test_cart_requires_login(self):
        response = self.client.get(reverse("add_to_cart", args=[self.product.id]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_add_to_cart_authenticated(self):
        self.client.login(username="user1", password="TestPass123!")
        response = self.client.get(reverse("add_to_cart", args=[self.product.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session["cart"][str(self.product.id)], 1)

    def test_cart_change_quantity(self):
        self.client.login(username="user1", password="TestPass123!")
        self.client.get(reverse("add_to_cart", args=[self.product.id]))
        self.client.get(reverse("cart_change", args=[self.product.id, "1"]))
        self.assertEqual(self.client.session["cart"][str(self.product.id)], 2)

    def test_cart_remove(self):
        self.client.login(username="user1", password="TestPass123!")
        self.client.get(reverse("add_to_cart", args=[self.product.id]))
        self.client.get(reverse("cart_remove", args=[self.product.id]))
        self.assertNotIn(str(self.product.id), self.client.session["cart"])

    def test_checkout_requires_login(self):
        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_admin_access(self):
        self.client.login(username="user1", password="TestPass123!")
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)

        self.client.login(username="admin1", password="AdminPass123!")
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 200)

    def test_404_nonexistent_product(self):
        """Несуществующий товар даёт 404 (для залогиненного пользователя)."""
        self.client.login(username="user1", password="TestPass123!")
        response = self.client.get(reverse("add_to_cart", args=[99999]))
        self.assertEqual(response.status_code, 404)