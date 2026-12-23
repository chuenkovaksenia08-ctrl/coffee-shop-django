from django.test import TestCase
from shop.models import Category, Product, Order, OrderItem, TimestampedModel


class ModelTests(TestCase):
    """Тесты моделей: создание, связи, временные метки, валидация."""

    def setUp(self):
        self.category = Category.objects.create(name="зерновой")
        self.product = Product.objects.create(
            name="Эфиопия Сидамо",
            type="зерновой",
            volume=250,
            price=890,
            stock=12,
            roast="светлая",
            category=self.category,
        )

    def test_category_creation(self):
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(self.category.name, "зерновой")

    def test_product_creation(self):
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(self.product.name, "Эфиопия Сидамо")
        self.assertEqual(self.product.price, 890)

    def test_product_category_relation(self):
        self.assertEqual(self.product.category, self.category)
        self.assertIn(self.product, self.category.product_set.all())

    def test_order_and_orderitem_creation(self):
        order = Order.objects.create(
            customer_name="Иван",
            address="Москва, ул. Ленина, 1",
            phone="89991234567",
            total=890,
            status="new",
        )
        item = OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=1,
            unit_price=890,
        )
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(item.product, self.product)
        self.assertEqual(item.order, order)

    def test_created_at_updated_at_auto(self):
        self.assertIsNotNone(self.product.created_at)
        self.assertIsNotNone(self.product.updated_at)

        old_updated = self.product.updated_at
        self.product.name = "Новое имя"
        self.product.save()
        self.product.refresh_from_db()
        self.assertGreater(self.product.updated_at, old_updated)

    def test_timestamped_model_is_abstract(self):
        self.assertTrue(TimestampedModel._meta.abstract)