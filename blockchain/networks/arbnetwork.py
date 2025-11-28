from blockchain.interfaces.web3friendlynetwork import Web3FriendlyNetwork
from web3 import Web3
from web3.middleware import geth_poa_middleware

from blockchain.networks.data import register_network
from config import ARBITRUM_API_URL, ARBITRUM_EXPLORER_LINK


@register_network("ARBITRUM")
class ArbNetwork(Web3FriendlyNetwork):

    def __init__(self):
        super().__init__()
        self.web3 = Web3(Web3.HTTPProvider(ARBITRUM_API_URL))
        self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
        self.explorer = ARBITRUM_EXPLORER_LINK
