from fastapi import FastAPI

from app.api.products import router as products_router


app = FastAPI(
    title="Product Service",
    version="1.0.0",
)

app.include_router(products_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}