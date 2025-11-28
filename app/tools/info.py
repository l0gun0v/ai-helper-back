from app.tools.utils import *


def get_token_info(user, token, network):
    try:
        info = get_token_fin_info(token)
        return (
            f"Total 24h: {info['total_24h']}\n"
            + f"Total 24h: {info['total_24h_usd']}$\n"
            + f"Liquidity: {info['liquidity_usd']}$\n"
        )
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)


def get_dex_info(user, dex):
    return f"{dex} TVL is {float('{:.2f}'.format(dexs[dex].get_tvl()))}$"
