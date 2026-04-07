import base64
import json

from django.test import TestCase
from rest_framework.test import APIClient
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from secure_payload.container import cache, publisher, crypto_service


class SecurePayloadApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        cache._store.clear()
        publisher.events.clear()
        self.public_key = serialization.load_pem_public_key(crypto_service.get_public_key_pem().encode('utf-8'))

    def encrypt(self, payload: dict) -> str:
        ciphertext = self.public_key.encrypt(
            json.dumps(payload).encode('utf-8'),
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
        )
        return base64.b64encode(ciphertext).decode('utf-8')

    def test_public_key_endpoint(self):
        response = self.client.get('/api/v1/keys/public')
        self.assertEqual(response.status_code, 200)
        self.assertIn('public_key_pem', response.json())

    def test_secure_payload_success(self):
        encrypted = self.encrypt({'name': 'Lakshmi', 'aadhaar_number': '999988887777', 'device_id': 'device-1'})
        response = self.client.post(
            '/api/v1/sandbox/secure-payload',
            {'partner_id': 'partner-1', 'encrypted_data': encrypted},
            format='json',
        )
        self.assertEqual(response.status_code, 202)
        self.assertEqual(len(publisher.events), 1)
        self.assertEqual(publisher.events[0].topic, 'Secure_Payload_Received')

    def test_secure_payload_rejects_malformed_decrypted_json(self):
        encrypted = self.encrypt({'name': 'Lakshmi', 'device_id': 'device-1'})
        response = self.client.post(
            '/api/v1/sandbox/secure-payload',
            {'partner_id': 'partner-2', 'encrypted_data': encrypted},
            format='json',
        )
        self.assertEqual(response.status_code, 422)

    def test_secure_payload_rejects_bad_ciphertext(self):
        response = self.client.post(
            '/api/v1/sandbox/secure-payload',
            {'partner_id': 'partner-3', 'encrypted_data': 'not-valid-base64'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)

    def test_rate_limit_blocks_after_capacity(self):
        encrypted = self.encrypt({'name': 'Lakshmi', 'aadhaar_number': '999988887777', 'device_id': 'device-1'})
        url = '/api/v1/sandbox/secure-payload'
        for _ in range(10):
            ok_response = self.client.post(url, {'partner_id': 'burst-partner', 'encrypted_data': encrypted}, format='json')
            self.assertEqual(ok_response.status_code, 202)
        blocked = self.client.post(url, {'partner_id': 'burst-partner', 'encrypted_data': encrypted}, format='json')
        self.assertEqual(blocked.status_code, 429)
