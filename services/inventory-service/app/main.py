from fastapi import FastAPI

from app.api.inventory import router as inventory_router
from app.api.reservations import router as reservations_router


app = FastAPI(
    title="Inventory Service",
    version="1.0.0",
)

app.include_router(inventory_router)
app.include_router(reservations_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}