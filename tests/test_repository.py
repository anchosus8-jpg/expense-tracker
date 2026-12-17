import json

import pytest

from inventory_app.errors import InventoryStorageError
from inventory_app.models import Product
from inventory_app.repository import JsonInventoryRepository


def test_load_returns_empty_list_when_data_file_is_missing(tmp_path) -> None:
    repository = JsonInventoryRepository(tmp_path / "inventory.json")

    assert repository.load() == []


def test_json_repository_round_trip(tmp_path) -> None:
    repository = JsonInventoryRepository(tmp_path / "nested" / "inventory.json")
    products = [Product("A-1", "Коробка", 7, 2)]

    repository.save(products)

    assert repository.load() == products


def test_load_rejects_invalid_json(tmp_path) -> None:
    path = tmp_path / "inventory.json"
    path.write_text("{", encoding="utf-8")

    with pytest.raises(InventoryStorageError, match="прочитать"):
        JsonInventoryRepository(path).load()


def test_load_rejects_invalid_product_record(tmp_path) -> None:
    path = tmp_path / "inventory.json"
    path.write_text(
        json.dumps([{"sku": "A-1", "name": "Box", "quantity": -1}]),
        encoding="utf-8",
    )

    with pytest.raises(InventoryStorageError, match="Некорректная запись"):
        JsonInventoryRepository(path).load()


def test_load_supports_legacy_record_without_minimum(tmp_path) -> None:
    path = tmp_path / "inventory.json"
    path.write_text(
        json.dumps([{"sku": "A-1", "name": "Box", "quantity": 3}]),
        encoding="utf-8",
    )

    assert JsonInventoryRepository(path).load() == [Product("A-1", "Box", 3, 5)]
