from __future__ import annotations

from db import Database
from services.cart import CartService
from services.catalog import CatalogService
from services.checkout import CheckoutService
from services.promotions import PromotionService
from services.sellers import SellerService
from services.testing import TestSupportService
from services.users import UserService


class ShoppingPlatform:
    def __init__(self, db_path: str = "shopping_agentic.db") -> None:
        self.db = Database(db_path)
        self.users = UserService(self.db)
        self.sellers = SellerService(self.db)
        self.catalog = CatalogService(self.db)
        self.cart = CartService(self.db)
        self.promotions = PromotionService(self.db)
        self.checkout = CheckoutService(self.db)
        self.testing = TestSupportService(self.db)

    def close(self) -> None:
        self.db.close()
