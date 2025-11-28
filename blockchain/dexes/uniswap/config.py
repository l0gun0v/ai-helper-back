from web3 import Web3

permit2_address = Web3.to_checksum_address("0x000000000022D473030F116dDEE9F6B43aC78BA3")
EXPIRATION = 9715454180
PERMIT_AMOUNT = 2**160 - 1
FEE = 3000
LOWER_TICK = -887220
UPPER_TICK = 887220
MINT_GAS = 4000000
POOL_GAS = 5000000

networksConfig = {
    "POLYGON": {
        "token": "MATIC",
        "gasBuffCheck": 3.0,
        "wrapped": Web3.to_checksum_address(
            "0x0d500B1d8E8eF31E21C99d1Db9A6444d3ADf1270"
        ),
        "pool": Web3.to_checksum_address("0xC36442b4a4522E871399CD717aBDD847Ab11FE88"),
    },
    "BNB": {
        "token": "BNB",
        "gasBuffCheck": 3.0,
        "wrapped": Web3.to_checksum_address(
            "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c"
        ),
        "pool": Web3.to_checksum_address("0x7b8a01b39d58278b5de7e48c8449c9f4f5170613"),
    },
}


structured_data = {
    "types": {
        "EIP712Domain": [
            {"name": "name", "type": "string"},
            {"name": "chainId", "type": "uint256"},
            {"name": "verifyingContract", "type": "address"},
        ],
        "PermitDetails": [
            {"name": "token", "type": "address"},
            {"name": "amount", "type": "uint160"},
            {"name": "expiration", "type": "uint48"},
            {"name": "nonce", "type": "uint48"},
        ],
        "PermitSingle": [
            {"name": "details", "type": "PermitDetails"},
            {"name": "spender", "type": "address"},
            {"name": "sigDeadline", "type": "uint256"},
        ],
    },
    "primaryType": "PermitSingle",
    "domain": {
        "name": "Permit2",
        "chainId": "",
        "verifyingContract": permit2_address,
    },
    "message": "",
}

PERMIT_COMMAND = "0a"

uniswap_url = "https://interface.gateway.uniswap.org/v2/quote"

uniswap_headers = {
    "accept": "*/*",
    "accept-language": "ru,en-US;q=0.9,en;q=0.8",
    "content-type": "text/plain;charset=UTF-8",
    "origin": "https://app.uniswap.org",
    "referer": "https://app.uniswap.org/",
    "sec-ch-ua": '"Google Chrome";v="123", "Not:A-Brand";v="8", "Chromium";v="123"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"macOS"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-site",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "x-request-source": "uniswap-web",
}
