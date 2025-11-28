from app.models import BuyTransaction
from app.serializers import BuyTransactionSerializer
from app.tools.utils import *


def get_price(user, network, token1, token2, amount=10**18):
    try:
        res, _ = dexs["SUSHISWAP"].get_price(
            butils, token1, token2, network, networks[network], amount
        )
        return res
    except Exception as e:
        return str(e)


def swap(user, network, token1, token2, amount, addressFrom):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    try:
        res, err = dexs["SUSHISWAP"].swap(
            pk=pk,
            token1=token1,
            token2=token2,
            amount=amount,
            network=network,
            net=networks[network],
        )
        if err is not None:
            return err
        return res
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)


def swap_with_price(user, network, token1, token2, amount, addressFrom, price):
    pk, index, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    try:
        res, _ = dexs["SUSHISWAP"].get_price(
            address=addressFrom,
            token1=token1,
            token2=token2,
            network=network,
            net=networks[network],
        )
        order = BuyTransactionSerializer(
            data={
                "user_id": user.id,
                "data": {
                    "token1": token1,
                    "token2": token2,
                    "amount": amount,
                    "user_pk_index": index,
                    "network": network,
                    "dex": "SUSHISWAP",
                    "price": price,
                },
            }
        )
        if order.is_valid():
            order.save()
            return res + "\n\nYou swap order is accepted"
        else:
            return res + f"\n\nYou swap order is not correct: {order.errors}"
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)
