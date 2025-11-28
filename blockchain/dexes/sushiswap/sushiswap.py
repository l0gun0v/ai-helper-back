from blockchain.dexes.sushiswap.utils import *
from blockchain.interfaces.dex import IDEX
from blockchain.interfaces.web3friendlynetwork import Web3FriendlyNetwork
from blockchain.utils import get_token_balance, approve_if_need
from blockchain.llama_api import get_protocol_tvl


class SushiSwap(IDEX):
    def swap(self, pk, token1, token2, amount, network, net: Web3FriendlyNetwork):
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)
        vtoken1 = validateTokens(token1, network)
        vtoken2 = validateTokens(token2, network)
        data, err = get_swap_data(
            token1=vtoken1,
            token2=vtoken2,
            amount=amount,
            to=account.address,
            chain_id=net.chain_id(),
        )
        if err is not None:
            return None, err

        result = ""
        all_gas = 0
        if token1 != zero:
            if get_token_balance(web3, token1, account.address) < amount:
                return None, "Insufficient token balance"

            res, ok, gas = approve_if_need(
                net, web3, pk, account.address, token1, amount, data["to"]
            )
            if not ok:
                return None, res
            result += res
            all_gas += gas
        balanceCheck = (
            web3.eth.get_balance(account.address)
            - int(data["value"])
            - int(data["gasSpent"] * 1.5 + all_gas) * web3.eth.gas_price
        )
        if balanceCheck < 0:
            return None, "Insufficient native balance"

        try:
            tx_hash, explorer_hash = net.send_tx(
                private_key=pk,
                address=data["to"],
                value=data["value"],
                data=data["txdata"],
                network_gas_buff=1.05,
                gas=data["gasSpent"],
            )
            result += f"Swap transaction in explorer {explorer_hash}"
        except Exception as e:
            print(str(e))
            return None, "Can't send transaction"
        return result, None

    def get_price(
        self,
        address,
        token1,
        token2,
        network,
        net: Web3FriendlyNetwork,
        amount_of_token1=10**18,
    ):
        token1 = validateTokens(token1, network)
        token2 = validateTokens(token2, network)

        data, err = get_swap_data(
            token1=token1,
            token2=token2,
            amount=amount_of_token1,
            to=address,
            chain_id=net.chain_id(),
        )
        if err is not None:
            return None, err
        return f"For {data['normalIn']} you will get {data['normalOut']}", data["quote"]

    def get_tvl(self):
        return get_protocol_tvl("sushiswap-v3")

    def claim_pool_or_close(
        self, pk, token, network, net: Web3FriendlyNetwork, close_pool=False
    ):
        pass

    def get_pool(self, token, network, net: Web3FriendlyNetwork):
        pass

    def add_liquidity_to_pool(
        self, pk, token, amount1, amount2, network, net: Web3FriendlyNetwork
    ):
        pass

    def create_pool(
        self, pk, token1, token2, amount1, amount2, network, net: Web3FriendlyNetwork
    ):
        pass
