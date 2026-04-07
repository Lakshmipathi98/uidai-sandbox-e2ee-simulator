from rest_framework import serializers


class SecurePayloadRequestSerializer(serializers.Serializer):
    encrypted_data = serializers.CharField()
    partner_id = serializers.CharField(max_length=100)


class PublicKeyResponseSerializer(serializers.Serializer):
    algorithm = serializers.CharField()
    key_id = serializers.CharField()
    public_key_pem = serializers.CharField()
