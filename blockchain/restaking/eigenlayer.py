import time

from blockchain.restaking.config import *
from blockchain.networks.data import networks
from blockchain.utils import get_token_balance, approve_if_need, get_data
from blockchain.restaking.abi import *


# stake to lido staked ether
def stake(pk, amount):
    net = networks[network]
    web3 = net.get_web3()
    account = web3.eth.account.from_key(pk)
    balanceCheck = (
        web3.eth.get_balance(account.address)
        - amount
        - int(stake_gas * web3.eth.gas_price)
    )
    if balanceCheck < 0:
        return None, "Insufficient native balance"
    result = ""
    tx_hash, explorer_hash = net.send_tx(
        private_key=pk,
        address=lido_address,
        value=amount,
        data=stake_data,
        network_gas_buff=1.02,
        gas=stake_gas,
    )
    result += f"Swap transaction in explorer {explorer_hash}"

    return result, None


def withdraw(pk, amount):
    net = networks[network]
    web3 = net.get_web3()
    account = web3.eth.account.from_key(pk)
    balanceCheck = web3.eth.get_balance(account.address) - int(
        stake_gas * web3.eth.gas_price
    )
    if balanceCheck < 0:
        return None, "Insufficient native balance"
    # TODO create withdraw request
    return (
        None,
        "Will be implemented in future versions, use uniswap to swap stETH to any other token",
    )


def claim(pk, amount):
    net = networks[network]
    web3 = net.get_web3()
    account = web3.eth.account.from_key(pk)
    balanceCheck = web3.eth.get_balance(account.address) - int(
        stake_gas * web3.eth.gas_price
    )
    if balanceCheck < 0:
        return None, "Insufficient native balance"
    # TODO claim after 7 days
    return (
        None,
        "Will be implemented in future versions, use uniswap to swap stETH to any other token",
    )


def get_staked_amount(address):
    return get_token_balance(networks[network].get_web3(), lido_address, address)


class Eigenlayer:

    def restake(self, pk, amount):
        net = networks[network]
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)

        res, err = self.get_restaked_amount(address=account.address)
        if err is not None:
            return err
        needDelegate = False
        if res == "":
            needDelegate = True
        result = ""
        res, ok, gas = approve_if_need(
            net, web3, pk, account.address, lido_address, amount, strategy_manager
        )
        if not ok:
            return None, res

        balanceCheck = (
            web3.eth.get_balance(account.address)
            - (gas + depositIntoStrategyGas + delegateToGas) * web3.eth.gas_price
        )
        if balanceCheck < 0:
            return None, result + "\nInsufficient native balance"
        try:
            depositIntoStrategyData = get_data(
                web3.eth.contract(abi=strategyManagerAbi).functions.depositIntoStrategy(
                    best_strategy, lido_address, amount
                )
            )

            tx_hash, explorer_hash = net.send_tx(
                private_key=pk,
                address=strategy_manager,
                value=0,
                data=depositIntoStrategyData,
                network_gas_buff=1.02,
                gas=depositIntoStrategyGas,
            )
            result += (
                f"Deposit into strategy transaction in explorer {explorer_hash}\n\n"
            )
            if needDelegate:
                time.sleep(5)

                delegateToData = get_data(
                    web3.eth.contract(abi=delegationManagerAbi).functions.delegateTo(
                        best_operator, approverSignatureAndExpiry, approverSalt
                    )
                )

                tx_hash, explorer_hash = net.send_tx(
                    private_key=pk,
                    address=delegationManager,
                    value=0,
                    data=delegateToData,
                    network_gas_buff=1.02,
                    gas=delegateToGas,
                )
                result += f"Delegate to operator in explorer {explorer_hash}\n"
        except Exception as e:
            print(str(e))
            return None, result + "\nProblems with sending transactions"
        return result, None

    def undelegate(self, pk):
        net = networks[network]
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)
        result = ""
        balanceCheck = (
            web3.eth.get_balance(account.address) - (undelegateGas) * web3.eth.gas_price
        )

        if balanceCheck < 0:
            return None, result + "\nInsufficient native balance"
        try:
            # TODO undelegate some amount not all
            # queueWithdrawalsData = get_data(
            #    web3.eth.contract(abi=delegationManagerAbi).functions.
            #    queueWithdrawals([([account.address], [amount], best_strategy)]))

            # tx_hash, explorer_hash = net.send_tx(
            #    private_key=pk,
            #    address=delegationManager,
            #    value=0,
            #    data=queueWithdrawalsData,
            #    network_gas_buff=1.02,
            #    gas=queueWithdrawalsGas,
            # )
            # result += f"Queue withdrawals transaction in explorer {explorer_hash}\n"

            # time.sleep(5)

            undelegateData = get_data(
                web3.eth.contract(abi=delegationManagerAbi).functions.undelegate(
                    account.address
                )
            )

            tx_hash, explorer_hash = net.send_tx(
                private_key=pk,
                address=delegationManager,
                value=0,
                data=undelegateData,
                network_gas_buff=1.02,
                gas=undelegateGas,
            )
            result += f"Undelegate transaction in explorer {explorer_hash}\n\n"
        except Exception as e:
            print(str(e))
            return None, result + "\nProblems with sending transactions"

        result += "You should wait about 7 days to withdraw stETH to contract"
        return result, None

    def get_restaked_amount(self, address):
        net = networks[network]
        web3 = net.get_web3()
        addresses, amount = (
            web3.eth.contract(abi=delegationManagerAbi, address=delegationManager)
            .functions.getDelegatableShares(address)
            .call()
        )
        result = ""
        for i in range(len(amount)):
            result += f"Restaked {amount[i] / 10 ** 18} to {addresses[i]}\n"
        return result, None

    def withdraw_from_restake(self, pk, amount=0):
        net = networks[network]
        web3 = net.get_web3()
        account = web3.eth.account.from_key(pk)
        result = ""
        balanceCheck = (
            web3.eth.get_balance(account.address) - (undelegateGas) * web3.eth.gas_price
        )

        if balanceCheck < 0:
            return None, result + "\nInsufficient native balance"
        # TODO implement withdraw to stETH contract
        return None, "Will be implemented in future versions"


EIGEN_LAYER = Eigenlayer()
