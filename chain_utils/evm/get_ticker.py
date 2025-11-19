import os
from functools import lru_cache
from typing import Any, Optional

from web3 import Web3
from web3.exceptions import BadFunctionCallOutput, ContractLogicError


class UnsupportedChainError(ValueError):
    """Raised when a chain is not supported by the ticker helper."""


_ERC20_SYMBOL_ABI = [
    {
        "inputs": [],
        "name": "symbol",
        "outputs": [{"internalType": "string", "name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function",
    }
]

_ERC20_SYMBOL_BYTES32_ABI = [
    {
        "inputs": [],
        "name": "symbol",
        "outputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
        "stateMutability": "view",
        "type": "function",
    }
]


@lru_cache(maxsize=4)
def get_web3(chain: str) -> Web3    :
    if chain.lower() != "bsc":
        raise UnsupportedChainError(f"Unsupported chain: {chain}")
    else:
        return Web3(Web3.HTTPProvider("https://bsc-dataseed.bnbchain.org/", request_kwargs={"timeout": 10}))


def _normalise_symbol(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        value = value.rstrip(b"\x00")
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            # Fallback – return hex string without 0x prefix
            return value.hex()
    return str(value)


def get_ticker(chain: str, token_address: str, provider_url: Optional[str] = None) -> str:
    """
    Fetch the ticker (symbol) for a given token address.

    Parameters
    ----------
    chain:
        Currently only ``"bsc"`` is supported.
    token_address:
        The ERC20 token address.
    provider_url:
        Optional override for the JSON-RPC endpoint. Defaults to the Binance
        public endpoint for BSC (``https://bsc-dataseed.bnbchain.org/``) or the value
        provided via the ``BSC_RPC_URL`` environment variable.
    """
    web3 = get_web3(chain)
    checksum_address = web3.to_checksum_address(token_address)

    # Try the standard ERC20 symbol signature first (returns string)
    contract = web3.eth.contract(address=checksum_address, abi=_ERC20_SYMBOL_ABI)
    try:
        symbol = contract.functions.symbol().call()
        result = _normalise_symbol(symbol)
        if result:
            return result
    except (BadFunctionCallOutput, ContractLogicError, ValueError):
        pass

    # Fallback to bytes32 signature, used by some older tokens
    contract_bytes = web3.eth.contract(address=checksum_address, abi=_ERC20_SYMBOL_BYTES32_ABI)
    try:
        symbol = contract_bytes.functions.symbol().call()
        result = _normalise_symbol(symbol)
        if result:
            return result
    except (BadFunctionCallOutput, ContractLogicError, ValueError) as exc:
        raise RuntimeError(
            f"Unable to fetch ticker for token {token_address} on {chain}"
        ) from exc

    raise RuntimeError(f"Token {token_address} returned an empty symbol on {chain}")


if __name__ == "__main__":
    import os
    os.environ["https_proxy"] = "http://127.0.0.1:10808"
    print(get_ticker("bsc", "0xe2c53b5e55beca05d008ae7ecd6a29fb0e4e4444"))