"""Subnet Guard: offline incentive simulator + anti-cheat harness
for Bittensor subnet designers.  No network, no keys, no TAO."""
from .consensus import EpochResult, owner_shares, run_epoch
from .model import Miner, Validator, make_honest_subnet

__version__ = "0.1.0"
__all__ = ["Miner", "Validator", "make_honest_subnet", "run_epoch",
           "owner_shares", "EpochResult", "__version__"]
