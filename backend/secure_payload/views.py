import logging
import uuid

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from secure_payload.container import crypto_service, publisher
from secure_payload.exceptions import CryptoError, PayloadValidationError
from secure_payload.serializers import PublicKeyResponseSerializer, SecurePayloadRequestSerializer

logger = logging.getLogger(__name__)


class HealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({'status': 'ok'})


class PublicKeyView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        response = PublicKeyResponseSerializer(
            {
                'algorithm': crypto_service.metadata.algorithm,
                'key_id': crypto_service.metadata.key_id,
                'public_key_pem': crypto_service.get_public_key_pem(),
            }
        )
        return Response(response.data)


class SecurePayloadView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = SecurePayloadRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        partner_id = serializer.validated_data['partner_id']
        encrypted_data = serializer.validated_data['encrypted_data']

        try:
            identity_payload = crypto_service.decrypt_payload(encrypted_data)
        except CryptoError as exc:
            logger.warning('Decryption failure for partner_id=%s: %s', partner_id, exc)
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except PayloadValidationError as exc:
            logger.warning('Malformed payload for partner_id=%s: %s', partner_id, exc)
            return Response({'error': str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        transaction_id = str(uuid.uuid4())
        event_payload = {
            'transaction_id': transaction_id,
            'partner_id': partner_id,
            'payload': identity_payload,
            'status': 'verified',
        }
        publisher.publish(topic='Secure_Payload_Received', key=partner_id, value=event_payload)

        return Response(
            {
                'message': 'Secure payload processed successfully',
                'transaction_id': transaction_id,
                'event_topic': 'Secure_Payload_Received',
            },
            status=status.HTTP_202_ACCEPTED,
        )
