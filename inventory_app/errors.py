class InventoryError(Exception):
    """Base exception for expected inventory operation failures."""


class ProductValidationError(InventoryError):
    """Raised when a product or stock movement has invalid values."""


class DuplicateProductError(InventoryError):
    """Raised when a product SKU is already in the inventory."""


class ProductNotFoundError(InventoryError):
    """Raised when an operation references an unknown SKU."""


class InsufficientStockError(InventoryError):
    """Raised when a stock issue exceeds the available quantity."""


class InventoryStorageError(InventoryError):
    """Raised when inventory data cannot be read or written."""
