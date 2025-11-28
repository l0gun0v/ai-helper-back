import time

zero = "0x0000000000000000000000000000000000000000"
tokenABI = '[{"constant":true,"inputs":[],"name":"name","outputs":[{"name":"","type":"string"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[{"name":"_spender","type":"address"},{"name":"_value","type":"uint256"}],"name":"approve","outputs":[{"name":"success","type":"bool"}],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[],"name":"totalSupply","outputs":[{"name":"","type":"uint256"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[{"name":"_from","type":"address"},{"name":"_to","type":"address"},{"name":"_value","type":"uint256"}],"name":"transferFrom","outputs":[{"name":"success","type":"bool"}],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[],"name":"decimals","outputs":[{"name":"","type":"uint8"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[{"name":"_value","type":"uint256"}],"name":"burn","outputs":[{"name":"success","type":"bool"}],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[{"name":"","type":"address"}],"name":"balanceOf","outputs":[{"name":"","type":"uint256"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[{"name":"_from","type":"address"},{"name":"_value","type":"uint256"}],"name":"burnFrom","outputs":[{"name":"success","type":"bool"}],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[],"name":"symbol","outputs":[{"name":"","type":"string"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[{"name":"_to","type":"address"},{"name":"_value","type":"uint256"}],"name":"transfer","outputs":[],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":false,"inputs":[{"name":"_spender","type":"address"},{"name":"_value","type":"uint256"},{"name":"_extraData","type":"bytes"}],"name":"approveAndCall","outputs":[{"name":"success","type":"bool"}],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[{"name":"","type":"address"},{"name":"","type":"address"}],"name":"allowance","outputs":[{"name":"","type":"uint256"}],"payable":false,"stateMutability":"view","type":"function"},{"inputs":[{"name":"initialSupply","type":"uint256"},{"name":"tokenName","type":"string"},{"name":"tokenSymbol","type":"string"}],"payable":false,"stateMutability":"nonpayable","type":"constructor"},{"anonymous":false,"inputs":[{"indexed":true,"name":"from","type":"address"},{"indexed":true,"name":"to","type":"address"},{"indexed":false,"name":"value","type":"uint256"}],"name":"Transfer","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"name":"from","type":"address"},{"indexed":false,"name":"value","type":"uint256"}],"name":"Burn","type":"event"}]'
ALLOWANCE_AMOUNT = 2**255 - 1


def get_data(function):
    return function.build_transaction(
        {
            "gas": 1000000,
            "to": zero,
        }
    )["data"]


def get_increase_allowance(web3, amount, spender):
    data = get_data(web3.eth.contract(abi=tokenABI).functions.approve(spender, amount))
    return data


def get_token_balance(web3, token, address):
    amount = (
        web3.eth.contract(abi=tokenABI, address=token)
        .functions.balanceOf(address)
        .call()
    )
    return amount


def approve_if_need(net, web3, pk, owner, token, amount, spender):

    allowance = (
        web3.eth.contract(abi=tokenABI, address=token)
        .functions.allowance(owner, spender)
        .call()
    )
    if allowance < amount:
        try:
            balanceCheck = web3.eth.get_balance(owner) - int(
                300000 * web3.eth.gas_price
            )
            if not balanceCheck:
                return "Can't approve, insufficient native balance", False, 0
            allowance_data = get_increase_allowance(web3, ALLOWANCE_AMOUNT, spender)
            tx_hash, explorer_hash = net.send_tx(
                private_key=pk,
                address=token,
                value=0,
                data=allowance_data,
                network_gas_buff=1.05,
                gas=300000,
            )
            time.sleep(5)
            return f"Approve transaction in explorer {explorer_hash}\n\n", True, 300000
        except Exception as e:
            print(str(e))
            return "Can't approve", False, 0
    return "", True, 0
