class CryptoError(Exception):
    """Raised when encryption or decryption fails."""


class PayloadValidationError(Exception):
    """Raised when decrypted JSON is not valid for business processing."""
