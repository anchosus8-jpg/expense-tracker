import json
import os
import datetime


def load_inventory(path="inventory.json", default_inventory=[]):
    if not os.path.exists(path):
        return default_inventory
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
            print("Файл склада имеет неверный формат, загружен пустой список.")
            return []
    except Exception as error:
        print("Не удалось прочитать файл склада:", error)
        return []


def save_inventory(inventory, path="inventory.json"):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(inventory, file, ensure_ascii=False, indent=2)


def main():
    inventory = load_inventory()
    while True:
        print("\n=== Складской учёт v1 ===")
        print("1. Показать товары")
        print("2. Добавить товар")
        print("3. Принять товар на склад")
        print("4. Списать товар")
        print("5. Показать товары с низким остатком")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == "1":
            if len(inventory) == 0:
                print("Склад пока пуст.")
            else:
                print("\nАртикул | Название | Количество | Мин. остаток")
                for item in inventory:
                    print(
                        item["sku"],
                        "|",
                        item["name"],
                        "|",
                        item["quantity"],
                        "|",
                        item["minimum"],
                    )
        elif choice == "2":
            sku = input("Артикул: ").strip()
            name = input("Название: ").strip()
            if sku == "":
                print("Артикул не может быть пустым.")
            else:
                found = False
                for item in inventory:
                    if item["sku"] == sku:
                        found = True
                if found:
                    print("Товар с таким артикулом уже существует.")
                elif name == "":
                    print("Название не может быть пустым.")
                else:
                    try:
                        quantity = int(input("Начальное количество: "))
                        minimum = int(input("Минимальный остаток (по умолчанию 5): ") or "5")
                        if quantity < 0:
                            print("Количество не может быть отрицательным.")
                        elif minimum < 0:
                            print("Минимальный остаток не может быть отрицательным.")
                        else:
                            inventory.append(
                                {
                                    "sku": sku,
                                    "name": name,
                                    "quantity": quantity,
                                    "minimum": minimum,
                                }
                            )
                            save_inventory(inventory)
                            print("Товар добавлен.")
                    except Exception:
                        print("Введите целое число.")
        elif choice == "3":
            sku = input("Артикул товара: ").strip()
            amount = input("Количество для приёмки: ")
            try:
                amount = int(amount)
                if amount <= 0:
                    print("Количество должно быть больше нуля.")
                else:
                    found = False
                    for item in inventory:
                        if item["sku"] == sku:
                            item["quantity"] = item["quantity"] + amount
                            found = True
                    if found:
                        save_inventory(inventory)
                        print("Остаток увеличен.")
                    else:
                        print("Товар не найден.")
            except Exception:
                print("Введите целое число.")
        elif choice == "4":
            sku = input("Артикул товара: ").strip()
            amount = input("Количество для списания: ")
            try:
                amount = int(amount)
                if amount <= 0:
                    print("Количество должно быть больше нуля.")
                else:
                    found = False
                    for item in inventory:
                        if item["sku"] == sku:
                            found = True
                            if item["quantity"] >= amount:
                                item["quantity"] = item["quantity"] - amount
                                save_inventory(inventory)
                                print("Товар списан.")
                            else:
                                print("На складе недостаточно товара.")
                    if not found:
                        print("Товар не найден.")
            except Exception:
                print("Введите целое число.")
        elif choice == "5":
            found = False
            for item in inventory:
                if item["quantity"] <= item["minimum"]:
                    print(
                        item["sku"],
                        "|",
                        item["name"],
                        "| Остаток:",
                        item["quantity"],
                    )
                    found = True
            if not found:
                print("Товаров с низким остатком нет.")
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
