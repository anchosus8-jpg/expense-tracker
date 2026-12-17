from pathlib import Path

from inventory_app.cli import run_cli
from inventory_app.repository import JsonInventoryRepository
from inventory_app.service import InventoryService


def main() -> None:
    data_path = Path(__file__).resolve().with_name("inventory.json")
    repository = JsonInventoryRepository(data_path)
    service = InventoryService(repository)
    run_cli(service)


if __name__ == "__main__":
    main()
