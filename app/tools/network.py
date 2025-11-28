from app.tools.utils import *


def create_wallet(user):
    address, pk = networks[DEFAULT_NETWORK_FOR_WALLET_CREATION].create_wallet()
    user.eth_private_key.append(pk)
    user.eth_address.append(address)
    user.save()
    return f"New address: {address}\nNew private key: {pk}"


def add_wallet(user, pk):
    address = networks["POLYGON"].check_pk(pk)
    if address is not None:
        user.eth_private_key.append(pk)
        user.eth_address.append(address)
        user.save()
        return f"Add new wallet with address: {address}"
    else:
        return f"Wrong private key, please double check"


def get_balance(user, address, network):
    if networks.get(network, None) is not None:
        try:
            balance = networks[network].get_balance(address=address)
            return f"Your balance in {network.lower()} for address {address} is {balance / 10 ** 18}"
        except Exception as e:
            return str(e)


def send_transaction(user, addressFrom, addressTo, value, network):
    pk, _, err = check_network_and_get_pk(
        user=user, address=addressFrom, network=network
    )
    if err is not None:
        return err
    try:
        tx_hash, explorer_link = networks[network].send(
            private_key=pk, address=addressTo, value=value, network_gas_buff=1.05
        )
        return f"Transaction sent successfully {explorer_link}"
    except Exception as e:
        return str(e)


def get_token_balance(user, address, token, network):
    try:
        web3 = networks[network].get_web3()
        amount = butils.get_token_balance(web3, token, address) / 10**18
        return f"Your balance is {amount}"
    except Exception as e:
        full_traceback = traceback.format_exc()
        print(full_traceback)
        return str(e)
    pass
