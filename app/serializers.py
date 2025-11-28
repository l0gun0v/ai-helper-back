from rest_framework import serializers
from app.models import User, Chat, BuyTransaction


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "login",
            "password",
        ]


class ChatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = [
            "id",
            "user_id",
        ]


class BuyTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuyTransaction
        fields = ["id", "user_id", "data"]
