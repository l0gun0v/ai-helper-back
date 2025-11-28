import json

from django.http import JsonResponse
from marshmallow import Schema, fields
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from http import HTTPStatus
from app.messages import send_message, get_suggestions, get_initial_suggestions

from rest_framework.permissions import IsAuthenticated

from app.messages import send_message
from app.models import Chat, Embeddings
from app.serializers import ChatSerializer
from utils.utils import load_schema, lock_user_mutex, unlock_user_mutex


class MessageSchema(Schema):
    message = fields.String(required=True)
    chat_id = fields.Number(required=False, default=0)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def send_message_to_chat(request):
    data, err = load_schema(request, MessageSchema())
    if err is not None:
        return err

    user = request.user

    chat, err = load_chat(user, data)
    if err is not None:
        return err
    if not lock_user_mutex(user, 180):
        JsonResponse(
            {
                "error": "There is some interaction with your account, please wait before it end"
            },
            status=HTTPStatus.BAD_REQUEST,
        )
    response = send_message(user.login, data["message"], chat)

    suggestions = get_suggestions(user.login, chat)
    print(response, suggestions)

    unlock_user_mutex(user)

    return JsonResponse(
        {"message": response, "suggestions": suggestions}, status=HTTPStatus.OK
    )


class ResetSchema(Schema):
    chat_id = fields.Number(required=False, default=0)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def reset(request):
    data, err = load_schema(request, ResetSchema())
    if err is not None:
        return err

    user = request.user

    chat, err = load_chat(user, data)
    if err is not None:
        return err

    chat.messages = []
    chat.save()

    return JsonResponse({"response": "Ok"}, status=HTTPStatus.OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def new_chat(request):
    user = request.user

    chat_id, err = create_chat(user)
    if err is not None:
        return err

    return JsonResponse(
        {"id": chat_id, "suggestions": get_initial_suggestions()}, status=HTTPStatus.OK
    )


class GetHistorySchema(Schema):
    chat_id = fields.Number(required=False, default=0)
    with_messages = fields.Boolean(required=False, default=False)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def get_chat_history(request):
    data, err = load_schema(request, GetHistorySchema())
    if err is not None:
        return err

    user = request.user

    chat, err = load_chat(user, data)
    if err is not None:
        return err

    return JsonResponse({"response": chat.messages}, status=HTTPStatus.OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def get_history(request):
    data, err = load_schema(request, GetHistorySchema())
    if err is not None:
        return err

    user = request.user

    chats, err = load_chats(user, data)
    if err is not None:
        return err

    return JsonResponse({"response": chats}, status=HTTPStatus.OK)


@api_view(["GET"])
def get_embedding(request, id):
    if id == "" or id is None:
        return JsonResponse({"error": "wrong id format"}, status=HTTPStatus.BAD_REQUEST)
    x = Embeddings.objects.filter(id_string=id)
    if len(x) > 0:
        return JsonResponse({"response": x[0].embedding}, status=HTTPStatus.OK)
    return JsonResponse({"response": "no embedding for this id"}, status=HTTPStatus.OK)

@api_view(["GET"])
def info(request):
    res = {"result": "helper api"}
    return JsonResponse(res, status=HTTPStatus.OK)


def load_chat(user, data):
    chat_id = data["chat_id"]
    try:
        chats = Chat.objects.filter(user_id=user.id, id=chat_id)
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
