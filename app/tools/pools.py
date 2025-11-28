from app.tools.utils import *


def create_pool(user, network, token1, token2, amount1, amount2, addressFrom):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    try:
        res, token, err = dexs["UNISWAP"].create_pool(
            pk=pk,
            token1=token1,
            token2=token2,
            amount1=amount1,
            amount2=amount2,
            network=network,
            net=networks[network],
        )
        if token is not None:
            user.pools.append(token)
            user.save()
        if err is not None:
            return err
        return res
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)


def add_liquidity(user, network, pool_id, amount1, amount2, addressFrom):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err

    token = None
    for i in user.pools:
        if i["token_id"] == pool_id:
            token = i
    if token is None:
        return "You don't have pool with such id"

    try:
        res, err = dexs["UNISWAP"].add_liquidity_to_pool(
            pk=pk,
            token=token,
            amount1=amount1,
            amount2=amount2,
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


def get_pool_info(user, pool_id, network):
    token = None
    # {'token_id': pool_id}
    for i in user.pools:
        if i["token_id"] == pool_id and network == i["network"]:
            token = i
    if token is None:
        return "You don't have pool with such id"

    try:
        res = dexs["UNISWAP"].get_pool(
            token=token, network=network, net=networks[network]
        )
        return res
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)


def close_pool(user, pool_id, network):
    token = None
    # {'token_id': pool_id}
    for i in user.pools:
        if i["token_id"] == pool_id and network == i["network"]:
            token = i
    if token is None:
        return "You don't have pool with such id"
    pk, _, err = check_network_and_get_pk(
        user=user, address=token["owner"], network=network
    )
    if err is not None:
        return err
    try:
        res, err = dexs["UNISWAP"].claim_pool_or_close(
            pk=pk, close_pool=True, token=token, network=network, net=networks[network]
        )
        return res
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)


def claim_pool_reward(user, pool_id, network):
    token = None
    # {'token_id': pool_id}
    for i in user.pools:
        if i["token_id"] == pool_id and network == i["network"]:
            token = i
    if token is None:
        return "You don't have pool with such id"
    pk, _, err = check_network_and_get_pk(
        user=user, address=token["owner"], network=network
    )
    if err is not None:
        return err
    try:
        res, err = dexs["UNISWAP"].claim_pool_or_close(
            pk=pk, close_pool=False, token=token, network=network, net=networks[network]
        )
        return res
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)
