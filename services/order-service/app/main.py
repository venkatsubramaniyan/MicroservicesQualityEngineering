from fastapi import FastAPI

from app.api.orders import router as orders_router


app = FastAPI(
    title="Order Service",
    version="1.0.0",
)

app.include_router(orders_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}