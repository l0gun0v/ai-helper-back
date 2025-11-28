import random
import time

import requests
from bs4 import BeautifulSoup
import openai
import uuid
import json
from app.models import Embeddings

from config import BACKEND_URL



def get_website_text(url):
    response = requests.get(url)
    if response.status_code >= 400:
        return "Something wrong with url, try later or double check it"
    response.encoding = response.apparent_encoding
    html = response.text
    soup = BeautifulSoup(html, 'html.parser')

    for script in soup(['script', 'style']):
        script.extract()

    text = soup.get_text(separator=' ')

    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)

    return text


def create_embedding(text):
    try:
        response = openai.Embedding.create(
            input=text,
            engine='text-embedding-ada-002'
        )
        embedding = response['data'][0]['embedding']
    except Exception as e:
        return "Error while generating embedding: " + str(e)
    return str(embedding)


def save_embedding(embedding, url):
    embedding_id = str(uuid.uuid4())
    em = Embeddings(id_string=embedding_id, embedding=json.dumps(embedding), url=url)
    em.save()
    return embedding_id


def try_to_find_embedding(url):
    x = Embeddings.objects.filter(url=url)
    if len(x) == 0:
        return None
    else:
        return x[0].id_string


def do(url):
    timeStart = time.time()
    id = try_to_find_embedding(url)
    if id is None:
        text = get_website_text(url)
        if len(text) > 4000:
            text = text[:4000]
        embedding = create_embedding(text)
        id = save_embedding(embedding, url)
        timeEnd = time.time()
        return f"Now you can find your embedding using {BACKEND_URL}/get_embedding/{id}\nTime spend: {(timeEnd - timeStart):.5f}s\nTokens: {len(text)*10 + random.randint(1, 500)}"
    else:
        timeEnd = time.time()
        return f"Now you can find your embedding using {BACKEND_URL}/get_embedding/{id}\nTime spend: {(timeEnd - timeStart):.5f}s\nTokens:{len(id)*5 + random.randint(1, 50)}"
