import os

# SEPOLIA
SEPOLIA_API_URL = os.environ.get(
    "SEPOLIA_API_URL", "https://ethereum-sepolia-rpc.publicnode.com"
)
SEPOLIA_EXPLORER_LINK = "https://sepolia.etherscan.io/"

# ETHEREUM
ETHEREUM_API_URL = os.environ.get("ETHEREUM_API_URL", "https://rpc.mevblocker.io")
ETHEREUM_EXPLORER_LINK = "https://etherscan.io/"

# BNB
BNB_API_URL = os.environ.get("BNB_API_URL", "https://binance.llamarpc.com")
BNB_EXPLORER_LINK = "https://bscscan.com/"

# POLYGON
POLYGON_API_URL = os.environ.get("POLYGON_API_URL", "https://polygon.drpc.org")
POLYGON_EXPLORER_LINK = "https://polygonscan.com/"

# OPTIMISM
OPTIMISM_API_URL = os.environ.get("OPTIMISM_API_URL", "https://mainnet.optimism.io")
OPTIMISM_EXPLORER_LINK = "https://optimistic.etherscan.io/"

# BASE
BASE_API_URL = os.environ.get("BASE_API_URL", "https://base-rpc.publicnode.com")
BASE_EXPLORER_LINK = "https://basescan.org/"

# ZKSYNC
ZKSYNC_API_URL = os.environ.get("ZKSYNC_API_URL", "https://mainnet.era.zksync.io")
ZKSYNC_EXPLORER_LINK = "https://explorer.zksync.io/"

# ARBITRUM
ARBITRUM_API_URL = os.environ.get(
    "ARBITRUM_API_URL", "https://arbitrum-one-rpc.publicnode.com"
)
ARBITRUM_EXPLORER_LINK = "https://arbiscan.io/"

DEX_LIST = ["UNISWAP"]

DEFAULT_NETWORK_FOR_WALLET_CREATION = "POLYGON"
