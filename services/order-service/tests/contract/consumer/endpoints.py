class ProductContractEndpoints:
    GET_PRODUCT = "/api/v1/products/{product_id}"
    GET_PRODUCTS_BATCH = "/api/v1/products/batch"


class InventoryContractEndpoints:
    RESERVE_STOCK = "/api/v1/inventory/reservations"
    RELEASE_STOCK = (
        "/api/v1/inventory/reservations/{reservation_id}/release"
    )