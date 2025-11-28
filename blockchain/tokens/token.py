import blockchain.tokens.utils as utils


class Token:
    def __init__(self, code, name, chain, address):
        self.code = code
        self.name = name
        self.chain = chain
        self.address = address

    def get_token_fin_info(self):
        return utils.get_token_fin_info(self.address)
