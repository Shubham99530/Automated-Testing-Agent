class ShoppingAppError(Exception):
    """Base application error."""


class ValidationError(ShoppingAppError):
    """Invalid input or state."""


class AuthenticationError(ShoppingAppError):
    """Invalid credentials."""


class NotFoundError(ShoppingAppError):
    """Entity not found."""


class UnsupportedCapabilityError(ShoppingAppError):
    """Requested feature is not supported by current prototype."""


class InsufficientStockError(ShoppingAppError):
    """Inventory is insufficient."""


class InsufficientWalletError(ShoppingAppError):
    """Wallet balance is insufficient."""


class AssertionFailedError(ShoppingAppError):
    """A testing assertion failed."""
