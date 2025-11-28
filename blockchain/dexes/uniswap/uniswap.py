import copy

from eth_account.messages import encode_structured_data
from web3.contract import Contract
from blockchain.dexes.uniswap.abi import *
from blockchain.dexes.uniswap.utils.utils import *
from blockchain.llama_api import get_protocol_tvl
from blockchain.interfaces.dex import IDEX
from blockchain.interfaces.web3friendlynetwork import Web3FriendlyNetwork
from blockchain.dexes.uniswap.config import *


class Uniswap(IDEX):

    def get_tvl(self):
        return get_protocol_tvl("uniswap-v3")

    def swap(self, pk, token1, token2, amount, network, net: Web3FriendlyNetwork):
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)
        vtoken1 = validateTokens(token1, network)
        vtoken2 = validateTokens(token2, network)
        data = get_swap_data(
            chain_id=net.chain_id(),
            token1=vtoken1,
            token2=vtoken2,
            amount=amount,
            sender=account.address,
        )
        all_gas = 0

        result = ""

        if token1 != zero:
            if get_token_balance(web3, token1, account.address) < amount:
                return None, "Insufficient token balance"

            res, ok, gas = approve_if_need(
                net, web3, pk, account.address, token1, amount, permit2_address
            )
            if not ok:
                return None, res
            result += res
            all_gas += gas

            permit_allowance = (
                web3.eth.contract(abi=permitABI, address=permit2_address)
                .functions.allowance(
                    account.address, vtoken1, data["methodParameters"]["to"]
                )
                .call()
            )

            if permit_allowance[0] < amount or permit_allowance[1] != EXPIRATION:
                try:
                    permit_data = get_permit_data(
                        account=account,
                        web3=web3,
                        token_address=vtoken1,
                        amount=PERMIT_AMOUNT,
                        expiration=EXPIRATION,
                        nonce=permit_allowance[2],
                        spender=data["methodParameters"]["to"],
                        deadline=EXPIRATION,
                        chain_id=net.chain_id(),
                    )
                    data["methodParameters"]["calldata"], data["gasUseEstimate"] = (
                        add_permit_to_data(
                            web3,
                            data["methodParameters"]["calldata"],
                            data["gasUseEstimate"],
                            permit_data,
                            1000000,
                        )
                    )
                except Exception as e:
                    print(str(e))
                    return None, "Can't permit"

        balanceCheck = (
            web3.eth.get_balance(account.address)
            - int(data["methodParameters"]["value"], 16)
            - int(
                (data["gasUseEstimate"] * 1.5 * web3.eth.gas_price + all_gas)
                * networksConfig[network]["gasBuffCheck"]
            )
        )

        if balanceCheck < 0:
            return None, result + "Insufficient native balance"

        try:
            tx_hash, explorer_hash = net.send_tx(
                private_key=pk,
                address=data["methodParameters"]["to"],
                value=int(data["methodParameters"]["value"], 16),
                data=data["methodParameters"]["calldata"],
                network_gas_buff=1.05,
                gas=data["gasUseEstimate"],
            )
            result += f"Swap transaction in explorer {explorer_hash}"
        except Exception as e:
            print(str(e))
            return None, "Can't send transaction"
        return result, None

    def create_pool(
        self, pk, token1, token2, amount1, amount2, network, net: Web3FriendlyNetwork
    ):
        token1Orig = token1
        token2Orig = token2
        result = ""
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)
        refund = False
        value = 0
        all_gas = 0
        pool = networksConfig[network]["pool"]
        tokens = [token1, token2]

        def check_token(_token, _amount, index):
            if _token == zero:
                nonlocal refund, value, tokens
                tokens[index] = networksConfig[network]["wrapped"]
                refund = True
                value = _amount
            else:
                if get_token_balance(web3, _token, account.address) < _amount:
                    return "Insufficient token{} balance".format(index + 1)
                nonlocal result, all_gas
                res, ok, gas = approve_if_need(
                    net, web3, pk, account.address, _token, _amount, pool
                )
                if not ok:
                    return res
                result += res
                all_gas += gas
            return None

        err = check_token(token1, amount1, 0)
        if err is not None:
            return None, err
        check_token(token2, amount2, 1)
        if err is not None:
            return None, err

        token1, token2 = tokens[0], tokens[1]

        if token2 == token1:
            return None, "You can't create pool for same tokens"

        balanceCheck = (
            web3.eth.get_balance(account.address)
            - value
            - (MINT_GAS + all_gas)
            * web3.eth.gas_price
            * networksConfig[network]["gasBuffCheck"]
        )

        if balanceCheck < 0:
            return None, result + "Insufficient native balance"

        if token1 > token2:
            token1, token2 = token2, token1
            amount1, amount2 = amount2, amount1

        token = None
        data = get_mint_data(
            web3, token1, token2, amount1, amount2, account.address, refund
        )
        tx_hash, explorer_link = net.send_tx(
            private_key=pk,
            address=pool,
            value=value,
            gas=MINT_GAS,
            data=data,
            network_gas_buff=1.05,
        )
        result += f"Mint transaction in explorer {explorer_link}"

        try:
            poolContract: Contract = web3.eth.contract(abi=poolABI)
            receipt = web3.eth.wait_for_transaction_receipt(tx_hash)
            logs = poolContract.events.Transfer().process_receipt(receipt)
            token = {
                "token_id": logs[0]["args"]["tokenId"],
                "token1": token1Orig,
                "token2": token2Orig,
                "network": network,
                "owner": account.address,
            }
        except Exception as e:
            print(str(e))
            result += " \n\nCan't parse tokenId from receipt, transaction is reverted"

        return result, token, None

    def add_liquidity_to_pool(
        self, pk, token, amount1, amount2, network, net: Web3FriendlyNetwork
    ):
        result = ""
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)
        refund = False
        value = 0
        all_gas = 0
        pool = networksConfig[network]["pool"]

        def check_token(token_name, amount):
            if token[token_name] == zero:
                nonlocal refund, value
                refund = True
                value = amount1
            else:
                if (
                    get_token_balance(web3, token[token_name], account.address)
                    < amount1
                ):
                    return "Insufficient " + token_name + " balance"
                nonlocal result, all_gas
                res, ok, gas = approve_if_need(
                    net, web3, pk, account.address, token[token_name], amount, pool
                )
                if not ok:
                    return res
                result += res
                all_gas += gas
            return None

        err = check_token("token1", amount1)
        if err is not None:
            return None, err

        err = check_token("token2", amount2)
        if err is not None:
            return None, err

        balanceCheck = (
            web3.eth.get_balance(account.address)
            - value
            - (MINT_GAS + all_gas)
            * web3.eth.gas_price
            * networksConfig[network]["gasBuffCheck"]
        )

        if balanceCheck < 0:
            return None, result + "Insufficient native balance"

        data = get_increase_liquidity(web3, token["token_id"], amount1, amount2, refund)
        tx_hash, explorer_link = net.send_tx(
            private_key=pk,
            address=pool,
            value=value,
            gas=MINT_GAS,
            data=data,
            network_gas_buff=1.05,
        )
        result += f"Add liquidity transaction in explorer {explorer_link}"
        return result, None

    def get_pool(self, token, network, net: Web3FriendlyNetwork):
        web3 = net.get_web3()
        data = get_pool_info(
            web3, token["token_id"], network, with_liquidity_and_reward=True
        )
        return (
            f"Pool with token_id: {token['token_id']}\n"
            f"Liquidity of token1({data['token1']}): {data['token1liquidity']}\n"
            f"Reward of token1({data['token1']}): {data['token1reward']}\n"
            f"Liquidity of token2({data['token2']}): {data['token2liquidity']}\n"
            f"Reward of token2({data['token2']}): {data['token2reward']}\n"
        )

    def claim_pool_or_close(
        self, pk, token, network, net: Web3FriendlyNetwork, close_pool=False
    ):
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)

        balanceCheck = (
            web3.eth.get_balance(account.address)
            - MINT_GAS * web3.eth.gas_price * networksConfig[network]["gasBuffCheck"]
        )

        if balanceCheck < 0:
            return None, "Insufficient native balance"

        data = get_pool_info(
            web3, token["token_id"], network, with_liquidity_and_reward=False
        )
        data = get_collect_liquidity(
            web3,
            token["token_id"],
            account.address,
            position=data,
            close_pool=close_pool,
            unwrap1=(token["token1"] == zero),
            unwrap2=(token["token2"] == zero),
        )
        tx_hash, explorer_link = net.send_tx(
            private_key=pk,
            address=networksConfig[network]["pool"],
            value=0,
            gas=MINT_GAS,
            data=data,
            network_gas_buff=1.05,
        )
        result = f"Add liquidity transaction in explorer {explorer_link}"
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

        data = get_swap_data(
            chain_id=net.chain_id(),
            token1=token1,
            token2=token2,
            amount=amount_of_token1,
            sender=address,
        )
        return (
            f"Current price: for {data['amountDecimals']} you will get {data['quoteDecimals']}",
            data["quote"],
        )


def get_permit_data(
    account,
    web3,
    token_address,
    amount,
    expiration: int,
    nonce: int,
    spender,
    deadline: int,
    chain_id,
):
    permit_details = {
        "token": token_address,
        "amount": amount,
        "expiration": expiration,
        "nonce": nonce,
    }
    permit_single = {
        "details": permit_details,
        "spender": spender,
        "sigDeadline": deadline,
    }
    structured: dict = copy.deepcopy(structured_data)
    structured["message"] = permit_single
    structured["domain"]["chainId"] = chain_id
    permit_single_as_tuple = (
        (token_address, amount, expiration, nonce),
        spender,
        deadline,
    )
    message = encode_structured_data(structured)
    signed_message = account.sign_message(message)
    data = get_data(
        web3.eth.contract(abi=permitABI).functions.permit(
            account.address, permit_single_as_tuple, signed_message.signature
        )
    )
    return data[74:].replace(
        "0010000000000000000000000000000000000000000000000000000000000000",
        "000e000000000000000000000000000000000000000000000000000000000000",
    )


def add_permit_to_data(web3, data, gas, new_input, add_to_gas):
    contract = web3.eth.contract(abi=routerABI)
    old_data = contract.decode_function_input(data)[1]
    commands = PERMIT_COMMAND + old_data["commands"].hex()
    inputs = old_data["inputs"]
    inputs.insert(0, bytes.fromhex(new_input))
    gas += add_to_gas
    data = get_data(contract.functions.execute(bytes.fromhex(commands), inputs))
    return data, gas


def get_mint_data(web3, token1, token2, amount1, amount2, user_address, refund=False):
    pool = web3.eth.contract(abi=poolABI)
    mintData = [
        bytes.fromhex(
            get_data(
                pool.functions.mint(
                    (
                        token1,
                        token2,
                        FEE,
                        LOWER_TICK,
                        UPPER_TICK,
                        amount1,
                        amount2,
                        0,
                        0,
                        user_address,
                        2**256 - 1,
                    )
                )
            )[2:]
        )
    ]
    if refund:
        mintData.append(bytes.fromhex(get_data(pool.functions.refundETH())[2:]))
    return get_data(pool.functions.multicall(mintData))


def get_increase_liquidity(web3, token, amount1, amount2, refund=False):
    pool = web3.eth.contract(abi=poolABI)
    mintData = [
        bytes.fromhex(
            get_data(
                pool.functions.increaseLiquidity(
                    (token, amount1, amount2, 0, 0, 2**256 - 1)
                )
            )[2:]
        )
    ]
    if refund:
        mintData.append(bytes.fromhex(get_data(pool.functions.refundETH())[2:]))
    return get_data(pool.functions.multicall(mintData))


def get_pool_info(web3, token, network, with_liquidity_and_reward=False):
    pool = web3.eth.contract(abi=poolABI, address=networksConfig[network]["pool"])
    position = pool.functions.positions(token).call()

    # 0 nonce uint96,
    # 1 operator address,
    # 2 token0 address,
    # 3 token1 address,
    # 4 fee uint24,
    # 5 tickLower int24,
    # 6 tickUpper int24,
    # 7 liquidity uint128,
    # 8 feeGrowthInside0LastX128 uint256,
    # 9 feeGrowthInside1LastX128 uint256,
    # 10 tokensOwed0 uint128,
    # 11 tokensOwed1 uint128

    parsedData = {
        "liquidity": position[7],
        "token1": position[2],
        "token2": position[3],
    }
    if with_liquidity_and_reward:
        liquidity = pool.functions.decreaseLiquidity(
            (token, position[7], 0, 0, 2**256 - 1)
        ).call()
        reward = pool.functions.collect((token, zero, 2**128 - 1, 2**128 - 1)).call()
        parsedData["token1reward"] = reward[0]
        parsedData["token2reward"] = reward[1]

        parsedData["token1liquidity"] = liquidity[0]
        parsedData["token2liquidity"] = liquidity[1]
    return parsedData


def get_collect_liquidity(
    web3, token, address, unwrap1=False, unwrap2=False, close_pool=False, position=None
):
    pool = web3.eth.contract(abi=poolABI)
    data = []
    if close_pool:
        data.append(
            bytes.fromhex(
                get_data(
                    pool.functions.decreaseLiquidity(
                        (token, position["liquidity"], 0, 0, EXPIRATION)
                    )
                )[2:]
            )
        )
    data.append(
        bytes.fromhex(
            get_data(pool.functions.collect((token, zero, 2**128 - 1, 2**128 - 1)))[2:]
        )
    )

    def unwrap_func(unwrapped, token_name):
        if unwrapped:
            data.append(bytes.fromhex(get_data(pool.functions.unwrap(0, address))[2:]))
        else:
            data.append(
                bytes.fromhex(
                    get_data(
                        pool.functions.sweepToken(position[token_name], 0, address)
                    )[2:]
                )
            )

    unwrap_func(unwrap1, "token1")
    unwrap_func(unwrap2, "token2")

    return get_data(pool.functions.multicall(data))
