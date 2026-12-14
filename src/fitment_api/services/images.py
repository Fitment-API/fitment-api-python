"""Service for Product Images API (/v1/images)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence, Union

from ..errors import ConfigurationError
from .base import BaseService

MAX_BATCH_ITEMS = 50


class ImagesService(BaseService):
    prefix = "/v1/images"

    def info(self) -> Any:
        return self._get(self.prefix)

    def brands(
        self,
        *,
        image_type: Optional[str] = None,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/brands",
            {"type": image_type, "q": q, "page": page, "limit": limit, "offset": offset},
        )

    def models(
        self,
        brand: str,
        *,
        image_type: Optional[str] = None,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/brands/{self._seg(brand, 'brand')}/models",
            {"type": image_type, "q": q, "page": page, "limit": limit, "offset": offset},
        )

    def search(
        self, brand: str, model: str, *, image_type: Optional[str] = None
    ) -> Any:
        if not brand.strip() or not model.strip():
            raise ConfigurationError('Both "brand" and "model" are required for images.search().')
        return self._get(
            f"{self.prefix}/search",
            {"brand": brand, "model": model, "type": image_type},
        )

    def batch(self, items: Sequence[Mapping[str, Any]]) -> Any:
        """Batch product image lookup (1..50 items) via POST /v1/images/batch."""
        item_list = [dict(item) for item in items]
        if not item_list:
            raise ConfigurationError("images.batch() requires a non-empty sequence of items.")
        if len(item_list) > MAX_BATCH_ITEMS:
            raise ConfigurationError(
                f"images.batch() accepts at most {MAX_BATCH_ITEMS} items per request (received {len(item_list)})."
            )
        return self._post(f"{self.prefix}/batch", json_body={"items": item_list})

    def products(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/products", params)

    def product(self, image_id: Union[int, str]) -> Any:
        return self._get(f"{self.prefix}/{self._seg(image_id, 'image_id')}")
