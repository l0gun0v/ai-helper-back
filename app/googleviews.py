import hashlib
import json
import os
import jwt
from http import HTTPStatus

import requests
from django.http import JsonResponse
from django.urls import path
from marshmallow import Schema, fields
from rest_framework.decorators import api_view

from rest_framework.authtoken.models import Token

import config
from app.models import User, TempState
from utils.utils import load_schema, random_string


class GenStateSchema(Schema):
    nonce = fields.String(required=False)
    frontend = fields.String(required=True)


@api_view(["POST"])
def gen_state(request):
    data, err = load_schema(request, GenStateSchema())
    if err is not None:
        return err
    state = hashlib.sha256(os.urandom(1024)).hexdigest()
    TempState(state=state, website=data["frontend"]).save()
    return JsonResponse(
        {"state": state, "client_id": config.GOOGLE_CLIENT_ID}, status=HTTPStatus.OK
    )


class ConfirmSchema(Schema):
    state = fields.String(required=True)
    code = fields.String(required=True)


@api_view(["POST"])
def confirm(request):
    data, err = load_schema(request, ConfirmSchema())
    if err is not None:
        return err
    temp_state = TempState.objects.filter(state=data["state"]).first()
    if not temp_state:
        return JsonResponse({"err": "incorrect state"}, status=HTTPStatus.BAD_REQUEST)
    state = temp_state.state
    code = data["code"]
    frontend = temp_state.website
    resp = requests.post(
        "https://oauth2.googleapis.com/token",
        json={
            "code": code,
            "client_id": config.GOOGLE_CLIENT_ID,
            "client_secret": config.GOOGLE_CLIENT_SECRET,
            "redirect_uri": frontend + "/api/google/code",
            "grant_type": "authorization_code",
        },
    )
    if resp.status_code != 200:
        return JsonResponse({}, status=HTTPStatus.BAD_REQUEST)

    id_token = resp.json()["id_token"]
    decoded = jwt.decode(id_token, options={"verify_signature": False})
    email = decoded["email"]
    if not User.objects.filter(email=email).exists():
        user = User(email=email, login=random_string(10), password=random_string(10))
        user.save()
    else:
        user = User.objects.filter(email=email).first()
    token = Token.objects.get_or_create(user=user)
    return JsonResponse({"token": str(token[0])}, status=HTTPStatus.OK)


google_urls = [path("gen_state", gen_state), path("confirm", confirm)]
