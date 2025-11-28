import requests

API_LINK = "https://api.dexscreener.com/latest/dex/"


def get_pair(chain, address):
    return requests.get(API_LINK + "pairs/{}/{},".format(chain, address)).json()


def get_token(address):
    return requests.get(API_LINK + "tokens/{},".format(address)).json()


def get_token_fin_info(address):
    total_24h = 0
    total_24h_usd = 0
    liquidity_usd = 0
    try:
        for pair in get_token(address)["pairs"]:
            volume_24 = pair["volume"]["h24"]
            usd_price = float(pair["priceUsd"]) if "priceUsd" in pair else 0
            total_24h += volume_24
            total_24h_usd += volume_24 * usd_price
            liquidity_usd += (
                pair["liquidity"]["usd"]
                if "liquidity" in pair and "usd" in pair["liquidity"]
                else 0
            )
    except Exception as e:
        print((str(e)))
    return {
        "total_24h": total_24h,
        "total_24h_usd": total_24h_usd,
        "liquidity_usd": liquidity_usd,
    }
