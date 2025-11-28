from blockchain.dexes.uniswap.config import *
import requests
import traceback
from blockchain.utils import *


def get_swap_data(chain_id, token1, token2, amount, sender):
    data = {
        "tokenInChainId": chain_id,
        "tokenIn": token1,
        "tokenOutChainId": chain_id,
        "tokenOut": token2,
        "amount": str(amount),
        "sendPortionEnabled": True,
        "type": "EXACT_INPUT",
        "intent": "quote",
        "configs": [
            {
                "protocols": ["V2", "V3", "MIXED"],
                "enableUniversalRouter": True,
                "routingType": "CLASSIC",
                "recipient": sender,
                "enableFeeOnTransferFeeFetching": True,
            }
        ],
    }
    try:
        response = requests.post(uniswap_url, headers=uniswap_headers, json=data)
        quote = response.json()["allQuotes"][0]["quote"]
        x = {
            "methodParameters": quote["methodParameters"],
            "gasUseEstimate": int(int(quote["gasUseEstimate"]) * 1.5),
            "quoteDecimals": float(quote["quoteDecimals"]),
            "amountDecimals": float(quote["amountDecimals"]),
            "quote": int(quote["quote"]),
        }
        return x
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback, str(e))
        raise Exception("Problems with uniswap api, try later")


def validateTokens(token, network):
    if token == zero:
        token = networksConfig[network]["token"]
    return token
