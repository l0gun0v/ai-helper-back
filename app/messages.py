from app.tool_calls import make_call
from gpt.gpt import GPT, get_questions
from app.models import User, Chat
from gpt.prompts import crypto_prompt
import openai
from config import GPT_API_KEY

gpt = GPT()
openai.api_key = GPT_API_KEY


def prepare_history(user, chats):
    history = "User addresses:\n\n"
    i = 1
    for address in user.eth_address:
        history += f"User {i} wallet address: {address}\n\n"
        i += 1
    history += "User pools:\n\n"
    i = 1
    for token in user.pools:
        history += f"Pool {i} data: {str(token)}\n\n"
        i += 1

    history += "Messages:\n\n"
    i = 1
    for message in chats.messages:
        history += f"Message {i}: {message}\n\n"
        i += 1

    return history


def get_initial_suggestions():
    return ["What can you do?", "Lets create a wallet."]


def get_suggestions(login, chat):
    user = User.objects.filter(login=login)[0]
    history = prepare_history(user, chat)
    completion = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": crypto_prompt.replace(
                    "###PLACEHOLDER_FOR_QUESTIONS_ANSWERS ", get_questions()
                ),
            },
            {"role": "assistant", "content": history},
            {
                "role": "user",
                "content": "Give me from ZERO to THREE suggestions what can I answer to your last message. "
                           "Separate them by new line."
                           "You should write ONLY the suggestions."
                           "If you dont want to write suggestions just leave message empty."
                           "Do not enumerate them."
                           "Preferably zero suggestions, but if you have good ones - give me up to three."
                           "Divide them by ONLY ONE new line.",
            },
        ],
    )
    return [
        suggestion
        for suggestion in completion.choices[0].message.content.split("\n")
        if not suggestion.isspace() and suggestion != ""
    ]


def send_message(login, message: str, chat):
    message.replace("\n\n", "\n")

    user = User.objects.filter(login=login)[0]
    history = prepare_history(user, chat)
    response = gpt.send_message(history, message)
    answer = response.content
    print(response)
    if 'function_call' in response:
        # if len(response.tool_calls) > 1:
        #   answer = "Too much operations per message"
        # else:

        answer = ""
        answer += make_call(response['function_call'], user) + "\n"


    if len(chat.messages) > 42:
        chat.messages = chat.messages[2:]
    chat.messages.append({"type": "user", "content": message})
    chat.messages.append({"type": "assistant", "content": answer})
    chat.save()
    return answer
