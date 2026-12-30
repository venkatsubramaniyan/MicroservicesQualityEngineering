class OrderNotFoundError(Exception):
    pass


class InactiveProductError(Exception):
    pass


class MixedCurrencyError(Exception):
    pass


class ProductUnavailableError(Exception):
    pass


class InventoryReservationError(Exception):
    pass


class DownstreamServiceError(Exception):
    pass


class OrderPersistenceError(Exception):
    pass