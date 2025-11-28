import json
import traceback
from blockchain.networks.data import networks
from blockchain.dexes.dex_maps import dexs
import blockchain.utils as butils
from blockchain.tokens.utils import get_token_fin_info
from config import DEFAULT_NETWORK_FOR_WALLET_CREATION


def check_network(network):
    if networks.get(network, None) is None:
        return "Wrong network is specified"
    return None


def check_network_and_get_pk(user, address, network):
    res = check_network(network)
    if res is not None:
        return None, 0, res
    try:
        index = user.eth_address.index(address)
        pk = user.eth_private_key[index]
        return pk, index, None
    except:
        return None, 0, f"I don't know pk of address {address}"
