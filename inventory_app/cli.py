import sys
from collections.abc import Callable
from typing import TextIO

from inventory_app.errors import InventoryError
from inventory_app.models import DEFAULT_MINIMUM_STOCK, Product
from inventory_app.service import InventoryService

InputReader = Callable[[str], str]
OutputWriter = Callable[[str], None]


def _show_products(service: InventoryService, write: OutputWriter) -> None:
    products = service.list_products()
    if not products:
        write("Склад пока пуст.")
        return

    write("Артикул | Название | Количество | Мин. остаток")
    for product in products:
        write(_format_product(product))


def _show_low_stock(service: InventoryService, write: OutputWriter) -> None:
    products = service.low_stock_products()
    if not products:
        write("Товаров с низким остатком нет.")
        return

    for product in products:
        write(_format_product(product))


def _format_product(product: Product) -> str:
    return f"{product.sku} | {product.name} | {product.quantity} | {product.minimum}"


def _add_product(
    service: InventoryService,
    read: InputReader,
    write: OutputWriter,
) -> None:
    sku = read("Артикул: ")
    name = read("Название: ")
    quantity = int(read("Начальное количество: "))
    minimum_input = read(f"Минимальный остаток (по умолчанию {DEFAULT_MINIMUM_STOCK}): ")
    minimum = int(minimum_input) if minimum_input else DEFAULT_MINIMUM_STOCK
    service.add_product(sku, name, quantity, minimum)
    write("Товар добавлен.")


def _receive_stock(
    service: InventoryService,
    read: InputReader,
    write: OutputWriter,
) -> None:
    sku = read("Артикул товара: ")
    amount = int(read("Количество для приёмки: "))
    product = service.receive_stock(sku, amount)
    write(f"Остаток товара {product.sku} увеличен до {product.quantity}.")


def _issue_stock(
    service: InventoryService,
    read: InputReader,
    write: OutputWriter,
) -> None:
    sku = read("Артикул товара: ")
    amount = int(read("Количество для списания: "))
    product = service.issue_stock(sku, amount)
    write(f"Остаток товара {product.sku} уменьшен до {product.quantity}.")


def run_cli(
    service: InventoryService,
    input_fn: InputReader | None = None,
    output: TextIO | None = None,
) -> None:
    read = input_fn or input
    stream = output or sys.stdout

    def write(message: str) -> None:
        print(message, file=stream)

    actions: dict[str, Callable[[], None]] = {
        "1": lambda: _show_products(service, write),
        "2": lambda: _add_product(service, read, write),
        "3": lambda: _receive_stock(service, read, write),
        "4": lambda: _issue_stock(service, read, write),
        "5": lambda: _show_low_stock(service, write),
    }

    while True:
        write("\n=== Складской учёт v2 ===")
        write("1. Показать товары")
        write("2. Добавить товар")
        write("3. Принять товар на склад")
        write("4. Списать товар")
        write("5. Показать товары с низким остатком")
        write("0. Выход")
        choice = read("Выберите действие: ").strip()
        if choice == "0":
            write("До свидания!")
            return

        action = actions.get(choice)
        if action is None:
            write("Неизвестная команда.")
            continue

        try:
            action()
        except (InventoryError, ValueError) as error:
            write(f"Ошибка: {error}")
