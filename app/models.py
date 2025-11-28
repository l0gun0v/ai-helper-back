from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import JSONField
from django.contrib.postgres.fields import ArrayField
from django.utils.timezone import now


class User(AbstractBaseUser):
    eth_private_key = ArrayField(
        models.CharField(max_length=200, unique=True), blank=True, default=list
    )
    pools = ArrayField(JSONField(), blank=True, default=list)
    eth_address = ArrayField(
        models.CharField(max_length=200, unique=True), blank=True, default=list
    )
    login = models.CharField(max_length=100, unique=True, blank=False)
    password = models.CharField(max_length=100, blank=False)
    email = models.EmailField(unique=True)

    lock_time = models.BigIntegerField(default=0)
    next_message_notifications = ArrayField(
        models.CharField(max_length=1000), blank=False, default=list
    )
    USERNAME_FIELD = "email"

    class Meta:
        ordering = ["id"]


class Chat(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, related_name="chats")
    messages = ArrayField(JSONField(), blank=True, default=list)

    class Meta:
        ordering = ["id"]


class Embeddings(models.Model):
    url = models.CharField(blank=False, unique=True)
    embedding = models.CharField()
    time = models.DateTimeField(default=now)
    id_string = models.CharField(blank=False, unique=True)
    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["url"]),
            models.Index(fields=["id_string"]),
        ]


class BuyTransaction(models.Model):
    user_id = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="BuyTransaction"
    )
    data = JSONField()
    max_time = models.BigIntegerField(default=9719185046, blank=False)
    done = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["done"]),
        ]


class PeriodicTransactions(models.Model):
    user_id = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="PeriodicTransactions"
    )
    data = JSONField()
    next_call_time = models.BigIntegerField(default=9719185046, blank=False)
    done = models.BooleanField(default=False, blank=False)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["done"]),
            models.Index(fields=["next_call_time"]),
        ]


class TempState(models.Model):
    state = models.CharField(max_length=200)
    website = models.CharField(max_length=100)
