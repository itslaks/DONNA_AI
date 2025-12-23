"""
blockchain_tracer.py
Blockchain and cryptocurrency transaction tracing for fraud investigations.
Supports Bitcoin, Ethereum, and other major cryptocurrencies.
"""

import logging
from typing import Dict, List, Optional, Any
import requests
from datetime import datetime

logger = logging.getLogger(__name__)


class BlockchainTracer:
    """Trace cryptocurrency transactions and addresses."""
    
    def __init__(self):
        self.bitcoin_api = "https://blockstream.info/api"
        self.ethereum_api = "https://api.etherscan.io/api"
        self.ethereum_api_key = None  # Set via config
    
    def trace_address(self, address: str, currency: str = "bitcoin") -> Dict[str, Any]:
        """
        Trace a cryptocurrency address.
        
        Args:
            address: Cryptocurrency address
            currency: Currency type (bitcoin, ethereum, etc.)
            
        Returns:
            Dict with transaction history and analysis
        """
        try:
            if currency.lower() == "bitcoin":
                return self._trace_bitcoin(address)
            elif currency.lower() == "ethereum":
                return self._trace_ethereum(address)
            else:
                return {"error": f"Unsupported currency: {currency}"}
        except Exception as e:
            logger.error(f"Error tracing address {address}: {e}")
            return {"error": str(e)}
    
    def _trace_bitcoin(self, address: str) -> Dict[str, Any]:
        """Trace Bitcoin address."""
        try:
            # Get address info
            url = f"{self.bitcoin_api}/address/{address}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Get transactions
            tx_url = f"{self.bitcoin_api}/address/{address}/txs"
            tx_response = requests.get(tx_url, timeout=10)
            transactions = tx_response.json() if tx_response.status_code == 200 else []
            
            return {
                "address": address,
                "currency": "bitcoin",
                "balance": data.get("chain_stats", {}).get("funded_txo_sum", 0) - data.get("chain_stats", {}).get("spent_txo_sum", 0),
                "transaction_count": data.get("chain_stats", {}).get("tx_count", 0),
                "transactions": transactions[:10],  # Limit to 10 most recent
                "first_seen": transactions[-1].get("status", {}).get("block_time") if transactions else None,
                "last_seen": transactions[0].get("status", {}).get("block_time") if transactions else None,
            }
        except Exception as e:
            logger.error(f"Error tracing Bitcoin address: {e}")
            return {"error": str(e)}
    
    def _trace_ethereum(self, address: str) -> Dict[str, Any]:
        """Trace Ethereum address."""
        try:
            # Get balance and transaction count
            url = f"{self.ethereum_api}"
            params = {
                "module": "account",
                "action": "balance",
                "address": address,
                "tag": "latest",
                "apikey": self.ethereum_api_key or "YourApiKeyToken"
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            # Get transactions
            tx_params = {
                "module": "account",
                "action": "txlist",
                "address": address,
                "startblock": 0,
                "endblock": 99999999,
                "sort": "desc",
                "apikey": self.ethereum_api_key or "YourApiKeyToken"
            }
            
            tx_response = requests.get(url, params=tx_params, timeout=10)
            tx_data = tx_response.json()
            
            transactions = tx_data.get("result", [])[:10] if tx_data.get("status") == "1" else []
            
            return {
                "address": address,
                "currency": "ethereum",
                "balance": int(data.get("result", 0)) / 1e18,  # Convert from Wei
                "transaction_count": len(transactions),
                "transactions": transactions,
            }
        except Exception as e:
            logger.error(f"Error tracing Ethereum address: {e}")
            return {"error": str(e)}
    
    def analyze_transaction_flow(self, addresses: List[str], currency: str = "bitcoin") -> Dict[str, Any]:
        """
        Analyze transaction flow between multiple addresses.
        
        Args:
            addresses: List of addresses to analyze
            currency: Currency type
            
        Returns:
            Dict with flow analysis
        """
        try:
            traced_addresses = []
            for address in addresses:
                trace = self.trace_address(address, currency)
                if "error" not in trace:
                    traced_addresses.append(trace)
            
            return {
                "addresses_analyzed": len(traced_addresses),
                "total_transactions": sum(addr.get("transaction_count", 0) for addr in traced_addresses),
                "addresses": traced_addresses,
                "analysis_timestamp": datetime.utcnow().isoformat() + "Z"
            }
        except Exception as e:
            logger.error(f"Error analyzing transaction flow: {e}")
            return {"error": str(e)}


def get_blockchain_tracer() -> BlockchainTracer:
    """Get singleton BlockchainTracer instance."""
    global _tracer
    if '_tracer' not in globals():
        _tracer = BlockchainTracer()
    return _tracer

