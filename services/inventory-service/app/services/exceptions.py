class InventoryNotFoundError(Exception):
    def __init__(self, product_id: str):
        self.product_id = product_id
        super().__init__(
            f"Inventory for product {product_id} not found"
        )


class InventoryAlreadyExistsError(Exception):
    def __init__(self, product_id: str):
        self.product_id = product_id
        super().__init__(
            f"Inventory for product {product_id} already exists"
        )


class InsufficientStockError(Exception):
    def __init__(
        self,
        product_id: str,
        requested: int,
        available: int,
    ):
        self.product_id = product_id
        self.requested = requested
        self.available = available

        super().__init__(
            f"Insufficient stock for product {product_id}: "
            f"requested={requested}, available={available}"
        )


class ReservationNotFoundError(Exception):
    pass


class ReservationConflictError(Exception):
    pass