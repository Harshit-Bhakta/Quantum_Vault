"""
Blockchain utilities for interacting with the DataVault smart contract
"""

from web3 import Web3
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Blockchain configuration
BLOCKCHAIN_URL = os.getenv('BLOCKCHAIN_URL', 'http://127.0.0.1:8545')
CONTRACT_ADDRESS = os.getenv('CONTRACT_ADDRESS')

# Connect to blockchain
w3 = Web3(Web3.HTTPProvider(BLOCKCHAIN_URL))

# Load contract ABI
CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "_recipient", "type": "address"},
            {"internalType": "bytes", "name": "_kyberCiphertext", "type": "bytes"},
            {"internalType": "bytes", "name": "_aesCiphertext", "type": "bytes"}
        ],
        "name": "storeData",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_recordId", "type": "uint256"}],
        "name": "getData",
        "outputs": [
            {"internalType": "bytes", "name": "kyberCiphertext", "type": "bytes"},
            {"internalType": "bytes", "name": "aesCiphertext", "type": "bytes"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getRecordCount",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "anonymous": False,
        "inputs": [
            {"indexed": True, "internalType": "uint256", "name": "recordId", "type": "uint256"},
            {"indexed": True, "internalType": "address", "name": "owner", "type": "address"},
            {"indexed": True, "internalType": "address", "name": "recipient", "type": "address"}
        ],
        "name": "DataStored",
        "type": "event"
    }
]


class BlockchainManager:
    """Manages interactions with the DataVault smart contract"""
    
    def __init__(self):
        """Initialize blockchain connection"""
        if not CONTRACT_ADDRESS:
            raise ValueError("CONTRACT_ADDRESS not set in .env file")
        
        print(f"🔗 Connecting to blockchain at {BLOCKCHAIN_URL}")
        print(f"📝 Contract address: {CONTRACT_ADDRESS}")
        
        # Check connection
        if not w3.is_connected():
            raise ConnectionError("Failed to connect to blockchain")
        
        print("✅ Connected to blockchain successfully!")
        
        # Load contract
        self.contract = w3.eth.contract(
            address=Web3.to_checksum_address(CONTRACT_ADDRESS),
            abi=CONTRACT_ABI
        )
        
        # Get default account (first account from Hardhat)
        self.default_account = w3.eth.accounts[0]
        print(f"👤 Using account: {self.default_account}")
    
    def store_encrypted_data(self, recipient_address, kyber_ciphertext_b64, aes_ciphertext_b64):
        """
        Store encrypted data on the blockchain
        
        Args:
            recipient_address (str): Ethereum address of the recipient
            kyber_ciphertext_b64 (str): Base64 encoded Kyber ciphertext
            aes_ciphertext_b64 (str): Base64 encoded AES ciphertext
            
        Returns:
            dict: Transaction receipt with record_id
        """
        print(f"📤 Storing encrypted data on blockchain...")
        
        import base64
        
        # Decode base64 to bytes
        kyber_bytes = base64.b64decode(kyber_ciphertext_b64)
        aes_bytes = base64.b64decode(aes_ciphertext_b64)
        
        # Build transaction
        tx = self.contract.functions.storeData(
            Web3.to_checksum_address(recipient_address),
            kyber_bytes,
            aes_bytes
        ).build_transaction({
            'from': self.default_account,
            'nonce': w3.eth.get_transaction_count(self.default_account),
            'gas': 2000000,
            'gasPrice': w3.eth.gas_price
        })
        
        # Sign and send transaction
       # Sign and send transaction
        signed_tx = w3.eth.account.sign_transaction(tx, private_key='0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80')
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        print(f"⏳ Waiting for transaction confirmation...")
        
        # Wait for transaction receipt
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Get the record ID from the current count
        record_count = self.contract.functions.getRecordCount().call()
        
        print(f"✅ Data stored successfully! Record ID: {record_count}")
        
        return {
            'success': True,
            'record_id': record_count,
            'transaction_hash': receipt['transactionHash'].hex(),
            'gas_used': receipt['gasUsed']
        }
    
    def retrieve_encrypted_data(self, record_id):
        """
        Retrieve encrypted data from the blockchain
        
        Args:
            record_id (int): The ID of the record to retrieve
            
        Returns:
            dict: Contains kyber_ciphertext and aes_ciphertext (base64)
        """
        print(f"📥 Retrieving record {record_id} from blockchain...")
        
        import base64
        
        # Call the contract
        kyber_bytes, aes_bytes = self.contract.functions.getData(record_id).call()
        
        print(f"✅ Data retrieved successfully!")
        
        return {
            'success': True,
            'record_id': record_id,
            'kyber_ciphertext': base64.b64encode(kyber_bytes).decode('utf-8'),
            'aes_ciphertext': base64.b64encode(aes_bytes).decode('utf-8')
        }
    
    def get_total_records(self):
        """Get the total number of records stored"""
        count = self.contract.functions.getRecordCount().call()
        return count


# Test the blockchain connection
if __name__ == "__main__":
    print("=" * 60)
    print("🧪 Testing Blockchain Connection")
    print("=" * 60)
    
    try:
        blockchain = BlockchainManager()
        
        # Test getting record count
        print("\n📝 Test 1: Get Record Count")
        count = blockchain.get_total_records()
        print(f"✅ Total records: {count}")
        
        print("\n" + "=" * 60)
        print("🎉 Blockchain connection test completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error: {e}")