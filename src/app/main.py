import logging
from typing import Any, Dict, List

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError

from app.config import Settings, get_settings
from app.exceptions import (
    AppException,
    BatchResult,
    CollectedError,
    SuccessResponseRoutes
)
from pydantic import BaseModel

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
# Log level can be overridden via APP_LOG_LEVEL (config loaded on first request)

app = FastAPI(title="Algorithm Service")
app.router.route_class = SuccessResponseRoutes

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

@app.get("/demo-infer")
def demo_infer(x: float, settings: Settings = Depends(get_settings)) -> dict:
    if x < 0:
        logging.error(f"Invalid input: x must be non-negative, x: {x}")
        raise AppException(code="INVALID_INPUT", message="x must be non-negative", http_status=422)

    # Here you would call your ML/DL model, possibly using torch / tf / jax, etc.
    y = x * 2.0

    return {
        "input": x,
        "output": y,
        "dependency_service_base_url": str(settings.dependency_service_base_url),
        "environment": settings.app_env.value,
    }

# ----- Batch (collect throwables, return 200 with results + errors) -----


class BatchInferItem(BaseModel):
    id: str = ""
    x: float


class BatchInferRequest(BaseModel):
    items: List[BatchInferItem]


def infer_one_item(item: BatchInferItem, settings: Settings) -> Dict[str, Any]:
    """May raise AppException; used inside collect_throwables."""
    if item.x < 0:
        logging.error(f"Invalid input: x must be non-negative, id: {item.id}, x: {item.x}")
        raise AppException(
            code="INVALID_INPUT",
            message="x must be non-negative",
            context={"id": item.id, "x": item.x}
        )
    y = item.x * 2.0
    return {
        "input": item.x,
        "output": y,
        "dependency_service_base_url": str(settings.dependency_service_base_url),
        "environment": settings.app_env.value,
    }


@app.post("/batch-infer")
def batch_infer(
    body: BatchInferRequest,
    settings: Settings = Depends(get_settings),
) -> dict:

    mixedResults: List[Any] = list(map(_map_item, body.items, settings))

    batch = BatchResult(results=  [
        v for v in mixedResults if isinstance(v, dict)
    ], errors= [
        v for v in mixedResults if isinstance(v, CollectedError)
    ])
    return batch

def _map_item(item: BatchInferItem, settings: Settings) -> Any:
    ctx = {"id": item.id, "x": item.x}
    try:
        out = infer_one_item(item, settings)
        return {"context": ctx, "data": out}
    except AppException as e:
        return CollectedError(
            code=e.code,
            message=e.message,
            context={**e.context, **ctx},
        )
