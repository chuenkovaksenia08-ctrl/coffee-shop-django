from django.test import TestCase
from django.contrib.auth.models import User
from shop.models import Category, Product
import openpyxl
from io import BytesIO


class ExportTests(TestCase):
    """Тесты выгрузки отчёта xlsx."""

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin2", email="a@a.com", password="AdminPass123!"
        )
        self.user = User.objects.create_user(username="user2", password="TestPass123!")
        self.category = Category.objects.create(name="зерновой")
        self.product = Product.objects.create(
            name="Эфиопия Сидамо", type="зерновой", volume=250,
            price=890, stock=12, roast="светлая", category=self.category,
        )

    def test_export_requires_admin(self):
        response = self.client.get("/export/")
        self.assertNotEqual(response.status_code, 200)

    def test_export_requires_staff(self):
        self.client.login(username="user2", password="TestPass123!")
        response = self.client.get("/export/")
        self.assertNotEqual(response.status_code, 200)

    def test_export_admin_gets_form(self):
        self.client.login(username="admin2", password="AdminPass123!")
        response = self.client.get("/export/")
        self.assertEqual(response.status_code, 200)

    def test_export_products_xlsx(self):
        self.client.login(username="admin2", password="AdminPass123!")
        response = self.client.post("/export/", {
            "tables": ["products"],
            "fields_products": ["name", "price"],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        wb = openpyxl.load_workbook(BytesIO(response.content))
        self.assertIn("Товары", wb.sheetnames)
        ws = wb["Товары"]
        self.assertEqual(ws.cell(row=1, column=1).value, "name")
        self.assertEqual(ws.cell(row=1, column=2).value, "price")
        self.assertEqual(ws.cell(row=2, column=1).value, "Эфиопия Сидамо")
        self.assertEqual(ws.cell(row=2, column=2).value, "890.00")
