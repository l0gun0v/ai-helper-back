import requests
from blockchain.dexes.sushiswap.config import *
from blockchain.utils import zero


def get_swap_data(token1, token2, amount, to, chain_id):
    try:
        url = f"https://api.sushi.com/swap/v4/{chain_id}"
        params = {
            "tokenIn": token1,
            "tokenOut": token2,
            "amount": str(amount),
            "maxPriceImpact": "0.001",
            "gasPrice": "30000000026",
            "to": to,
            "preferSushi": "true",
        }
        response = requests.get(url, params=params).json()
        normalOut = int(response["assumedAmountOut"]) / 10 ** (
            response["tokens"][-1]["decimals"]
        )
        outp = (
            int(response["assumedAmountOut"])
            / 10 ** (response["tokens"][-1]["decimals"])
            * 10**18
        )
        normalIn = int(response["amountIn"]) / 10 ** (response["tokens"][0]["decimals"])
        data = {
            "txdata": response["routeProcessorArgs"]["txdata"],
            "to": response["routeProcessorAddr"],
            "value": int(response["routeProcessorArgs"]["value"]),
            "assumedAmountOut": int(response["assumedAmountOut"]),
            "normalOut": normalOut,
            "gasSpent": int(response["gasSpent"]) * 2,
            "normalIn": normalIn,
            "quote": outp,
        }

        return data, None
    except Exception as e:
        print(str(e))
        return None, "can't get swap data"


def validateTokens(token, network):
    if token == zero:
        token = NATIVE
    return token
