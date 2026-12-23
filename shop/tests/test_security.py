from django.test import TestCase
from django.contrib.auth.models import User
from shop.models import Category, Product


class SecurityTests(TestCase):
    """Тесты безопасности: XSS, SQL-инъекции, хеширование паролей."""

    def setUp(self):
        self.user = User.objects.create_user(username="secuser", password="TestPass123!")
        self.category = Category.objects.create(name="зерновой")

    def test_password_is_hashed(self):
        self.assertNotEqual(self.user.password, "TestPass123!")
        self.assertTrue(
            self.user.password.startswith("pbkdf2_")
            or self.user.password.startswith("argon2")
        )

    def test_xss_product_name_escaped(self):
        Product.objects.create(
            name="<script>alert('xss')</script>",
            type="зерновой", volume=250, price=890, stock=1,
            roast="светлая", category=self.category,
        )
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "<script>alert('xss')</script>")
        self.assertContains(response, "&lt;script&gt;")

    def test_sql_injection_filter(self):
        response = self.client.get("/", {"type": "' OR 1=1 --"})
        self.assertEqual(response.status_code, 200)

    def test_sql_injection_max_price(self):
        response = self.client.get("/", {"max_price": "1; DROP TABLE shop_product; --"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Product.objects.count(), 0)