from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Product, Order, OrderItem, Category


def product_list(request):
    """Каталог товаров с фильтрацией (GET-параметры)."""
    qs = Product.objects.select_related('category').all()

    coffee_type = request.GET.get('type', '').strip()
    volume = request.GET.get('volume', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    roast = request.GET.get('roast', '').strip()

    if coffee_type:
        qs = qs.filter(type=coffee_type)
    if volume:
        try:
            qs = qs.filter(volume=int(volume))
        except ValueError:
            pass
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if roast:
        qs = qs.filter(roast=roast)

    context = {
        'products': qs,
        'filters': {
            'type': coffee_type,
            'volume': volume,
            'max_price': max_price,
            'roast': roast,
        },
        'cart_count': sum(request.session.get('cart', {}).values()),
    }
    return render(request, 'shop/product_list.html', context)


def add_to_cart(request, product_id):
    """Добавить товар в корзину (session). Только для зарегистрированных."""
    if not request.user.is_authenticated:
        messages.warning(request, 'Войдите, чтобы добавить товар в корзину.')
        return redirect('login')

    product = get_object_or_404(Product, pk=product_id)
    if product.stock <= 0:
        messages.error(request, 'Товар отсутствует на складе.')
        return redirect('product_list')

    cart = request.session.get('cart', {})
    qty = cart.get(str(product.id), 0) + 1
    if qty > product.stock:
        messages.warning(request, f'Доступно только {product.stock} шт.')
        return redirect('product_list')

    cart[str(product.id)] = qty
    request.session['cart'] = cart
    messages.success(request, f'«{product.name}» добавлен в корзину.')
    return redirect('product_list')


def cart_view(request):
    """Показ корзины."""
    cart = request.session.get('cart', {})
    items = []
    total = 0
    for pid, qty in cart.items():
        try:
            product = Product.objects.get(pk=int(pid))
        except Product.DoesNotExist:
            continue
        subtotal = product.price * qty
        total += subtotal
        items.append({'product': product, 'qty': qty, 'subtotal': subtotal})
    return render(request, 'shop/cart.html', {
        'items': items,
        'total': total,
        'cart_count': sum(cart.values()),
    })


def cart_remove(request, product_id):
    """Удалить товар из корзины."""
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)
    request.session['cart'] = cart
    return redirect('cart')


def cart_change(request, product_id, delta):
    """Изменить количество товара в корзине (+1 или -1)."""
    cart = request.session.get('cart', {})
    key = str(product_id)

    if key not in cart:
        return redirect('cart')

    try:
        delta_int = int(delta)
    except (TypeError, ValueError):
        return redirect('cart')

    product = get_object_or_404(Product, pk=product_id)
    new_qty = cart[key] + delta_int

    if new_qty < 1:
        cart.pop(key, None)
    elif new_qty > product.stock:
        messages.warning(request, f'Доступно только {product.stock} шт.')
    else:
        cart[key] = new_qty

    request.session['cart'] = cart
    return redirect('cart')


@login_required
def checkout(request):
    """Оформление заказа."""
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, 'Корзина пуста.')
        return redirect('product_list')

    items = []
    total = 0
    for pid, qty in cart.items():
        product = get_object_or_404(Product, pk=int(pid))
        if qty > product.stock:
            messages.error(request, f'Недостаточно «{product.name}» на складе (осталось {product.stock}).')
            return redirect('cart')
        subtotal = product.price * qty
        total += subtotal
        items.append((product, qty, subtotal))

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        address = request.POST.get('address', '').strip()
        phone = request.POST.get('phone', '').strip()

        errors = []
        if not name:
            errors.append('Введите имя.')
        if not address:
            errors.append('Введите адрес.')
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if len(digits) != 11:
            errors.append('Телефон должен содержать ровно 11 цифр.')

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'shop/checkout.html', {
                'items': items, 'total': total,
                'name': name, 'address': address, 'phone': phone
            })

        with transaction.atomic():
            order = Order.objects.create(
                customer_name=name,
                address=address,
                phone=digits,
                total=total,
                status='new',
            )
            for product, qty, subtotal in items:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=qty,
                    unit_price=product.price,
                )
                product.stock -= qty
                product.save()

        request.session['cart'] = {}
        messages.success(request, f'Заказ #{order.id} оформлен!')
        return redirect('order_success', order_id=order.id)

    return render(request, 'shop/checkout.html', {'items': items, 'total': total})


def order_success(request, order_id):
    """Страница успешного заказа."""
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'shop/order_success.html', {'order': order})
# ========== ВЫГРУЗКА ОТЧЁТА XLSX ДЛЯ АДМИНА ==========
import openpyxl
from django.http import HttpResponse
from django.contrib.admin.views.decorators import staff_member_required

EXPORTABLE = {
    'products': {
        'model': Product,
        'title': 'Товары',
        'fields': ['name', 'type', 'volume', 'price', 'stock', 'roast', 'created_at'],
    },
    'orders': {
        'model': Order,
        'title': 'Заказы',
        'fields': ['id', 'customer_name', 'address', 'phone', 'total', 'status', 'created_at'],
    },
    'order_items': {
        'model': OrderItem,
        'title': 'Позиции заказов',
        'fields': ['order_id', 'product__name', 'quantity', 'unit_price', 'created_at'],
    },
    'categories': {
        'model': Category,
        'title': 'Категории',
        'fields': ['id', 'name', 'created_at'],
    },
}


@staff_member_required
def export_report(request):
    """Админ выбирает таблицы и поля, получает xlsx."""
    if request.method == 'POST':
        selected_tables = request.POST.getlist('tables')
        if not selected_tables:
            messages.error(request, 'Выберите хотя бы одну таблицу.')
            return redirect('export_report')

        wb = openpyxl.Workbook()
        wb.remove(wb.active)

        for tkey in selected_tables:
            info = EXPORTABLE.get(tkey)
            if not info:
                continue
            fields = request.POST.getlist(f'fields_{tkey}')
            if not fields:
                fields = info['fields']

            ws = wb.create_sheet(title=info['title'][:31])
            ws.append(fields)

            for obj in info['model'].objects.all():
                row = []
                for f in fields:
                    val = obj
                    for part in f.split('__'):
                        val = getattr(val, part, '')
                    row.append(str(val))
                ws.append(row)

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="coffee_report.xlsx"'
        wb.save(response)
        return response

    return render(request, 'shop/export.html', {'exportable': EXPORTABLE})