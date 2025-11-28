from blockchain.interfaces.network import INetwork
from web3 import Web3


class Web3FriendlyNetwork(INetwork):
    def __init__(self):
        self.web3 = None
        self.explorer = None

    def create_wallet(self):
        account = self.web3.eth.account.create()
        return account.address, account.key.hex()

    def get_balance(self, address):
        return self.web3.eth.get_balance(address)

    def send(self, private_key, address, value, network_gas_buff=1.0):

        return self.send_tx(
            private_key=private_key,
            address=address,
            value=value,
            gas=21000,
            data="",
            network_gas_buff=1.05,
        )

    def send_tx(self, private_key, address, value, gas, data="", network_gas_buff=1.0):
        account = self.web3.eth.account.from_key(private_key)
        tx = {
            "nonce": self.web3.eth.get_transaction_count(account.address, "pending"),
            "gas": gas,
            "gasPrice": int(self.web3.eth.gas_price * network_gas_buff),
            "from": Web3.to_checksum_address(account.address),
            "chainId": self.web3.eth.chain_id,
            "value": value,
            "to": Web3.to_checksum_address(address),
            "data": data,
        }
        return self.sigh_and_send(account, tx)

    def sigh_and_send(self, account, tx):
        try:
            print(tx, account)
            signed_tx = account.sign_transaction(tx)
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.rawTransaction)
        except Exception as e:
            return str(e)
        return tx_hash.hex(), f"{self.explorer}tx/{tx_hash.hex()}"

    def check_pk(self, pk):
        try:
            account = self.web3.eth.account.from_key(pk)
            return account.address
        except:
            return None

    def get_web3(self):
        return self.web3

    def chain_id(self):
        return self.web3.eth.chain_id
