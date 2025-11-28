import json
import random
import string
import time
from http import HTTPStatus

from django.db import transaction
from django.http import JsonResponse
from marshmallow import ValidationError

from app.models import User


def load_schema(request, schema):
    res = {}
    try:
        req = json.loads(request.body.decode("utf-8"))
    except Exception as e:
        status_code = HTTPStatus.BAD_REQUEST
        res["errors"] = {"body": "Invalid request body"}
        return None, JsonResponse(res, status=status_code)
    try:
        data = schema.load(req)
    except ValidationError as err:
        res["errors"] = err.messages
        return None, JsonResponse(res, status=HTTPStatus.BAD_REQUEST)
    return data, None


def random_string(n):
    return "".join(
        random.choice(string.ascii_uppercase + string.digits) for _ in range(n)
    )


def lock_user_mutex(user, wait_time):
    try:
        with transaction.atomic():
            x = User.objects.filter(
                id=user.id, lock_time__lte=int(time.time())
            ).select_for_update()
            if len(x) == 0:
                return False
            x[0].lock_time = int(time.time() + wait_time)
            x[0].save()
        return True
    except Exception as e:
        print(str(e))
        return False


def unlock_user_mutex(user):
    try:
        with transaction.atomic():
            x = User.objects.filter(id=user.id).select_for_update()
            if len(x) == 0:
                return False
            x[0].lock_time = 0
            x[0].save()
        return True
    except:
        return False
