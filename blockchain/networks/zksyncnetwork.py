# from blockchain.interfaces.web3friendlynetwork import Web3FriendlyNetwork
# from web3 import Web3
# from web3.middleware import geth_poa_middleware

# from blockchain.networks.data import register_network
# from config import ZKSYNC_EXPLORER_LINK, ZKSYNC_API_URL


# @register_network("ZKSYNC")
# class ZKSYNCNetwork(Web3FriendlyNetwork):

#    def __init__(self):
#        super().__init__()
#        self.web3 = Web3(Web3.HTTPProvider(ZKSYNC_API_URL))
#        self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
#        self.explorer = ZKSYNC_EXPLORER_LINK
