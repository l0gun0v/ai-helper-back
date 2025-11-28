import json

from django.http import JsonResponse
from marshmallow import Schema, fields, ValidationError
from rest_framework.decorators import api_view
from http import HTTPStatus
from app.messages import send_message
from app.models import User, Chat
from app.serializers import UserSerializer, ChatSerializer


class MessageSchema(Schema):
    message = fields.String(required=True)
    login = fields.String(required=True)
    password = fields.String(required=True)


@api_view(["POST"])
def send_message_to_chat(request):
    data, err = load_schema(request, MessageSchema())
    if err is not None:
        return err

    user, err = load_user(data)
    if err is not None:
        return err

    chat, err = load_chat(user, data)
    if err is not None:
        return err

    response = send_message(user.login, data["message"], chat)
    return JsonResponse({"response": response}, status=HTTPStatus.OK)


class RegisterSchema(Schema):
    login = fields.String(required=True)
    password = fields.String(required=True)


@api_view(["POST"])
def register(request):
    data, err = load_schema(request, RegisterSchema())
    if err is not None:
        return err

    res = {}
    login, password = data["login"], data["password"]
    email = login + "@fake.com"
    if User.objects.filter(login=login):
        res["error"] = f"User with login '{login}' already exists."
        return JsonResponse(res, status=HTTPStatus.CONFLICT)
    user = User(login=login, password=password, email=email)

    try:
        user.save()
        res["response"] = "Ok"
        return JsonResponse(res, status=HTTPStatus.OK)
    except Exception as e:
        print(e)
        res["error"] = "Can't create user"
        return JsonResponse(res, status=HTTPStatus.INTERNAL_SERVER_ERROR)


class ResetSchema(Schema):
    login = fields.String(required=True)
    password = fields.String(required=True)
    chat_id = fields.Number(required=False, default=0)


@api_view(["POST"])
def reset(request):
    data, err = load_schema(request, ResetSchema())
    if err is not None:
        return err

    user, err = load_user(data)
    if err is not None:
        return err

    chat, err = load_chat(user, data)
    if err is not None:
        return err

    chat.messages = []
    chat.save()

    return JsonResponse({"response": "Ok"}, status=HTTPStatus.OK)


class NewChatSchema(Schema):
    login = fields.String(required=True)
    password = fields.String(required=True)


class GetHistorySchema(Schema):
    login = fields.String(required=True)
    password = fields.String(required=True)
    chat_id = fields.Number(required=False, default=0)
    with_messages = fields.Boolean(required=False, default=False)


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


def load_user(data):
    login, password = data["login"], data["password"]
    try:
        user = User.objects.filter(login=login)[0]
    except Exception as e:
        return None, JsonResponse(
            {"error": f"There is no user with login {login}."},
            status=HTTPStatus.UNAUTHORIZED,
        )
    if user.password != password:
        return None, JsonResponse(
            {"error": "Wrong password."}, status=HTTPStatus.UNAUTHORIZED
        )
    return user, None


def load_chat(user, data):
    try:
        chats = Chat.objects.filter(user_id=user.id)
        return chats[0], None
    except Exception as e:
        return None, JsonResponse(
            {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
        )


def load_chats(user, data):
    try:
        chats = Chat.objects.filter(user_id=user.id)
        chats_data = []
        for chat in chats:
            chat_data = {"id": chat.id}
            if data.get("with_messages", False):
                chat_data["history"] = chat.messages
            chats_data.append(chat_data)
        return chats_data, None
    except Exception as e:
        return None, JsonResponse(
            {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
        )


def create_chat(user):
    try:
        chat = ChatSerializer(data={"user_id": user.id})
        if chat.is_valid():
            chat.save()
        return chat.data.get("id"), None
    except Exception as e:
        return None, JsonResponse(
            {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
        )


@api_view(["POST"])
def new_chat(request):
    data, err = load_schema(request, NewChatSchema())
    if err is not None:
        return err

    user, err = load_user(data)
    if err is not None:
        return err

    chat_id, err = create_chat(user)
    if err is not None:
        return err

    return JsonResponse({"response": chat_id}, status=HTTPStatus.OK)
