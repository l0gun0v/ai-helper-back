import requests

API_LINK = "https://api.llama.fi/"


def get_protocol_tvl(protocol):
    return requests.get(API_LINK + "tvl/{}".format(protocol)).json()
