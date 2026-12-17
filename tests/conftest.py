import pytest

from inventory_app.service import InventoryService
from tests.helpers import MemoryInventoryRepository


@pytest.fixture
def repository() -> MemoryInventoryRepository:
    return MemoryInventoryRepository()


@pytest.fixture
def service(repository: MemoryInventoryRepository) -> InventoryService:
    return InventoryService(repository)
