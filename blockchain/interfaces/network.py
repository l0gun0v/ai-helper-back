class INetwork:
    def create_wallet(self):
        pass

    def get_balance(self, address):
        pass

    def send(self, private_key, address, value, network_gas_buff=1):
        pass

    def send_tx(self, private_key, address, value, gas, calldata, network_gas_buff=1):
        pass
