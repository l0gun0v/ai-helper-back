from blockchain.tokens.token import Token
from web3 import Web3

all_tokens = [
    # POLYGON
    # ["AGC", "Argocoin", "POLYGON", "0x2Ad2934d5BFB7912304754479Dd1f096D5C807Da"],
    # ["METAL", "METAL", "POLYGON", "0x200C234721b5e549c3693CCc93cF191f90dC2aF9"],
    # ["BONSAI", "Bonsai Token", "POLYGON", "0x3d2bD0e15829AA5C362a4144FdF4A1112fa29B5c"],
    # ["SPONGE", "Sponge", "POLYGON", "0x53dF32548214f51821CF1Fe4368109ac5DdeA1Ff"],
    [
        "WETH",
        "Wrapper Ethereum",
        "POLYGON",
        "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",
    ],
    [
        "WMATIC",
        "Wrapper Matic",
        "POLYGON",
        "0x0d500B1d8E8eF31E21C99d1Db9A6444d3ADf1270",
    ],
    [
        "USDT",
        "(PoS) Tether USD",
        "POLYGON",
        "0xc2132D05D31c914a87C6611C10748AEb04B58e8F",
    ],
    ["USDC", "USDC Coin", "POLYGON", "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359"],
    [
        "USDC",
        "(PoS) Bridged USDC Coin",
        "POLYGON",
        "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
    ],
    [
        "DAI",
        "Aave Polygon DAI",
        "POLYGON",
        "0x82E64f49Ed5EC1bC6e43DAD4FC8Af9bb3A2312EE",
    ],
    [
        "WBTC",
        "(PoS) Wrapped BTC (WBTC)",
        "POLYGON",
        "0x1BFD67037B42Cf73acF2047067bd4F2C47D9BfD6",
    ],
    # BNB (Binance)
    ["WBNB", "Wrapper BNB", "BNB", "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c"],
    [
        "ETH",
        "Binance-Peg Ethereum Token (ETH)",
        "BNB",
        "0x2170Ed0880ac9A755fd29B2688956BD959F933F8",
    ],
    [
        "USDT",
        "Binance-Peg BSC-USD (BSC-USD)",
        "BNB",
        "0x55d398326f99059fF775485246999027B3197955",
    ],
    [
        "USDC",
        "Binance-Peg USD Coin (USDC)",
        "BNB",
        "0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d",
    ],
    [
        "DAI",
        "Binance-Peg Dai Token (DAI)",
        "BNB",
        "0x1AF3F329e8BE154074D8769D1FFa4eE058B1DBc3",
    ],
    [
        "BTCB",
        "Binance-Peg BTCB Token (BTCB)",
        "BNB",
        "0x1AF3F329e8BE154074D8769D1FFa4eE058B1DBc3",
    ],
    # ETHEREUM
    [
        "stETH",
        "Lido Staked Ether",
        "ETHEREUM",
        "0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84",
    ],
]


def get_all_tokens():
    return [Token(*token) for token in all_tokens]


TOKENS = get_all_tokens()


def get_token_by_name(name):
    for token in TOKENS:
        if token.name == name or token.code == name:
            return token
    return None


def get_token_by_address(address):
    for token in get_all_tokens():
        if Web3.to_checksum_address(token.address) == Web3.to_checksum_address(address):
            return token
    return None
