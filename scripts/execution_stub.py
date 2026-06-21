"""
execution_stub.py
- Example functions to sign and send transactions via web3.
- Not invoked by default. Use for testnet only after review.
"""
import os
from web3 import Web3
from dotenv import load_dotenv
load_dotenv()

RPC = os.getenv("POLY_RPC_URL")
KEY = os.getenv("PRIVATE_KEY")
CONTRACT = os.getenv("CONTRACT_ADDRESS")

def send_trade(rpc, private_key, to_address, value_wei=0, data=b''):
    w3 = Web3(Web3.HTTPProvider(rpc))
    acct = w3.eth.account.from_key(private_key)
    nonce = w3.eth.get_transaction_count(acct.address)
    tx = {"to": to_address, "value": int(value_wei), "data": data, "nonce": nonce, "gas":300000}
    signed = w3.eth.account.sign_transaction(tx, private_key)
    txh = w3.eth.send_raw_transaction(signed.rawTransaction)
    return txh.hex()

if __name__ == "__main__":
    print("Execution stub (testnet only).")
