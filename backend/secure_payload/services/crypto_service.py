import base64
import json
from dataclasses import dataclass
from typing import Any, Dict

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from secure_payload.exceptions import CryptoError, PayloadValidationError
from secure_payload.services.keys import PRIVATE_KEY_PEM


REQUIRED_FIELDS = {'name', 'aadhaar_number', 'device_id'}


@dataclass(frozen=True)
class KeyMetadata:
    key_id: str = 'mock-rsa-key-1'
    algorithm: str = 'RSA-OAEP-SHA256'


class CryptoService:
    def __init__(self) -> None:
        self._private_key = serialization.load_pem_private_key(PRIVATE_KEY_PEM, password=None)
        self._public_key = self._private_key.public_key()
        self.metadata = KeyMetadata()

    def get_public_key_pem(self) -> str:
        return self._public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode('utf-8')

    def decrypt_payload(self, encrypted_data: str) -> Dict[str, Any]:
        try:
            ciphertext = base64.b64decode(encrypted_data)
        except Exception as exc:
            raise CryptoError('encrypted_data is not valid base64') from exc

        try:
            plaintext = self._private_key.decrypt(
                ciphertext,
                padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
            )
        except Exception as exc:
            raise CryptoError('RSA decryption failed') from exc

        try:
            data = json.loads(plaintext.decode('utf-8'))
        except Exception as exc:
            raise PayloadValidationError('Decrypted payload is not valid JSON') from exc

        if not isinstance(data, dict):
            raise PayloadValidationError('Decrypted payload must be a JSON object')

        missing = REQUIRED_FIELDS - set(data.keys())
        if missing:
            raise PayloadValidationError(f'Missing required field(s): {", ".join(sorted(missing))}')

        return data
