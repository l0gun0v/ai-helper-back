import openai
from config import GPT_API_KEY
from gpt.prompts import crypto_prompt, tools
from external.google import get_questions_from_google
from datetime import datetime, timedelta

QAtable = None
last_update_time = datetime.now()


def get_questions():
    global QAtable, last_update_time
    if QAtable is None or (datetime.now() - last_update_time > timedelta(hours=1)):
        QAtable = ""
        last_update_time = datetime.now()
        data = get_questions_from_google()
        index = 1
        for i in data:
            QAtable += f"Question{index}: {i[0]}\nAnswer{index}: {i[1]}"
            index += 1

    return QAtable


openai.api_key = GPT_API_KEY


class GPT:

    def send_message(self, history, user):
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
                {"role": "user", "content": user},
            ],
            functions=tools,
            function_call="auto"
        )
        return completion.choices[0].message
