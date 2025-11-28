import time
import traceback
from app.models import User, BuyTransaction, PeriodicTransactions
from blockchain.dexes.dex_maps import dexs
from blockchain.utils import zero
from utils.utils import load_schema, lock_user_mutex, unlock_user_mutex
from config import LISTENER_RESTART_TIME
from blockchain.networks.net_maps import networks


def parse_and_check_buy(actions):
    token_pairs = {}

    for action in actions:
        data = action.data
        token_pairs[
            data["network"]
            + "_"
            + data["dex"]
            + "_"
            + data["token1"]
            + "_"
            + data["token2"]
        ] = True

    for pair in token_pairs.keys():
        network, dex_name, token1, token2 = pair.split("_")
        _, amount = dexs[dex_name].get_price(
            address=zero,
            token1=token1,
            token2=token2,
            network=network,
            net=networks[network],
        )
        token_pairs[pair] = amount
    parsed_actions = {}
    for action in actions:
        data = action.data
        price = token_pairs[
            data["network"]
            + "_"
            + data["dex"]
            + "_"
            + data["token1"]
            + "_"
            + data["token2"]
        ]
        if price >= data["price"]:
            if parsed_actions.get(action.user_id, None) is None:
                parsed_actions[action.user_id] = []
                parsed_actions[action.user_id].append(action)

    return parsed_actions


def execute_buy(todo: dict):
    for user_id in todo.keys():
        # TODO call in threads
        user = User.objects.filter(email=user_id)[0]
        actions = todo[user_id]
        if not lock_user_mutex(user, len(actions) * 60):
            return
        for action in actions:
            try:
                pk = user.eth_private_key[action.data["user_pk_index"]]
                net = networks[action.data["network"]]
                res, err = dexs[action.data["dex"]].swap(
                    pk=pk,
                    token1=action.data["token1"],
                    token2=action.data["token2"],
                    amount=action.data["amount"],
                    network=action.data["network"],
                    net=net,
                )
                if err is not None:
                    continue
            except Exception as e:
                print(str(e))
            try:
                action_in_db = BuyTransaction.objects.filter(id=action.id)[0]
                action_in_db.done = True
                action_in_db.save()
            except Exception as e:
                print(str(e))

        unlock_user_mutex(user)


def run():
    """Should execute some transactions based of condition"""
    while True:
        start = time.time()
        try:
            actions = BuyTransaction.objects.filter(done=False)
            prepared_actions = parse_and_check_buy(actions)
            execute_buy(prepared_actions)

            # actions = PeriodicTransactions.objects.filter(done=False, next_call_time__lte=int(time.time()))
            # prepared_actions = parse_and_check_periodic(actions)
            # execute_periodic(prepared_actions)

        except Exception as e:
            print(traceback.format_exc())
            print(e)

        finish = time.time()
        time.sleep(LISTENER_RESTART_TIME - finish + start)


def execute_periodic(todo: dict):
    for user_id in todo.keys():
        # TODO call in threads
        user = User.objects.filter(id=user_id)[0]
        actions = todo[user]
        lock_user_mutex(user, len(actions) * 10)

        for action in actions:
            try:
                pk = user.eth_private_key[action.data["user_pk_index"]]
                net = networks[action.data["network"]]
                net.send(
                    private_key=pk,
                    address=action.data["to"],
                    value=action.data["value"],
                    network_gas_buff=1.05,
                )
            except Exception as e:
                print(str(e))
            try:
                action_in_db = PeriodicTransactions.objects.filter(id=action.id)[0]
                action_in_db.data["times"] -= 1
                if action_in_db.data["times"] == 0:
                    action_in_db.done = True
                else:
                    action_in_db.next_call_time = (
                        action_in_db.next_call_time + action_in_db.data["period"]
                    )
                action_in_db.save()
            except Exception as e:
                print(str(e))

        unlock_user_mutex(user)


def parse_and_check_periodic(actions):
    todo = {}

    return todo
