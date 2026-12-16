from django.db import models


class TimestampedModel(models.Model):
    """Абстрактная базовая модель: общие поля created_at и updated_at."""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        abstract = True


class Category(TimestampedModel):
    """Категория кофе (зерновой, молотый, растворимый, капсулы)."""
    name = models.CharField(max_length=100, verbose_name="Название категории")

    def __str__(self):
        return self.name


class Product(TimestampedModel):
    """Товар — кофе."""
    name = models.CharField(max_length=200, verbose_name="Название")
    type = models.CharField(max_length=50, verbose_name="Тип кофе")
    volume = models.IntegerField(verbose_name="Объём (г)")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    stock = models.IntegerField(default=0, verbose_name="Остаток")
    roast = models.CharField(max_length=50, verbose_name="Обжарка")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категория")

    def __str__(self):
        return self.name


class Order(TimestampedModel):
    """Заказ клиента."""
    customer_name = models.CharField(max_length=200, verbose_name="Имя клиента")
    address = models.CharField(max_length=500, verbose_name="Адрес")
    phone = models.CharField(max_length=11, verbose_name="Телефон")
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Сумма")
    status = models.CharField(max_length=50, default="new", verbose_name="Статус")

    def __str__(self):
        return f"Заказ #{self.id} — {self.customer_name}"


class OrderItem(TimestampedModel):
    """Позиция заказа — товар и количество."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.IntegerField(verbose_name="Количество")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за единицу")

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"