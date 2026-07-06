from .products import router as products_router
from .redeem import router as redeem_router
from .orders import router as orders_router
from .points import router as points_router

__all__ = ["products_router", "redeem_router", "orders_router", "points_router"]
