from app.tools.utils import *
from blockchain.restaking.eigenlayer import (
    stake,
    withdraw,
    get_staked_amount,
    EIGEN_LAYER,
    network,
)


def tool_stake(user, amount, addressFrom, **kwargs):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    res, err = stake(pk, amount)
    if err is not None:
        return err
    return res


def tool_withdraw(user, amount, addressFrom, **kwargs):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    res, err = withdraw(pk, amount)
    if err is not None:
        return err
    return res


def tool_get_staked_amount(user, addressFrom, **kwargs):
    return f"Your stETH balance is {get_staked_amount(addressFrom)}"


def tool_restake(user, amount, addressFrom, **kwargs):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    res, err = EIGEN_LAYER.restake(pk, amount)
    if err is not None:
        return err
    return res


def tool_undelegate(user, addressFrom, **kwargs):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    res, err = EIGEN_LAYER.undelegate(pk)
    if err is not None:
        return err
    return res


def tool_withdraw_from_restake(user, amount, addressFrom, **kwargs):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    res, err = EIGEN_LAYER.withdraw_from_restake(pk, amount)
    if err is not None:
        return err
    return res


def tool_get_restaked_amount(user, addressFrom, **kwargs):
    res, err = EIGEN_LAYER.get_restaked_amount(addressFrom)
    if err is not None:
        return err
    return res
