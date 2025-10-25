"""
Flask API for Quantum-Resistant Encrypted Data Vault
Provides endpoints for key generation, encryption, decryption, and blockchain storage
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from crypto_utils import QuantumCrypto
from blockchain_utils import BlockchainManager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize crypto and blockchain managers
crypto = QuantumCrypto()
blockchain = BlockchainManager()

print("=" * 60)
print("🚀 Quantum-Resistant Data Vault API Server")
print("=" * 60)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Quantum-Resistant Data Vault API is running',
        'blockchain_connected': True
    })


@app.route('/api/generate-keys', methods=['POST'])
def generate_keys():
    """Generate a new Kyber key pair"""
    try:
        print("\n🔑 API: Generating new key pair...")
        keys = crypto.generate_keypair()
        
        return jsonify({
            'success': True,
            'public_key': keys['public_key'],
            'private_key': keys['private_key'],
            'message': 'Key pair generated successfully'
        })
    
    except Exception as e:
        print(f"❌ Error generating keys: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/encrypt', methods=['POST'])
def encrypt_message():
    """Encrypt a message using recipient's public key"""
    try:
        data = request.get_json()
        
        recipient_public_key = data.get('recipient_public_key')
        message = data.get('message')
        recipient_address = data.get('recipient_address')
        
        if not recipient_public_key or not message or not recipient_address:
            return jsonify({
                'success': False,
                'error': 'Missing required fields: recipient_public_key, message, recipient_address'
            }), 400
        
        print(f"\n🔒 API: Encrypting message for recipient...")
        
        # Encrypt the message
        encrypted = crypto.encrypt_message(recipient_public_key, message)
        
        # Store on blockchain
        print("📤 API: Storing encrypted data on blockchain...")
        blockchain_result = blockchain.store_encrypted_data(
            recipient_address,
            encrypted['kyber_ciphertext'],
            encrypted['aes_ciphertext']
        )
        
        return jsonify({
            'success': True,
            'record_id': blockchain_result['record_id'],
            'transaction_hash': blockchain_result['transaction_hash'],
            'gas_used': blockchain_result['gas_used'],
            'message': 'Message encrypted and stored on blockchain successfully'
        })
    
    except Exception as e:
        print(f"❌ Error encrypting message: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/decrypt', methods=['POST'])
def decrypt_message():
    """Decrypt a message using recipient's private key"""
    try:
        data = request.get_json()
        
        record_id = data.get('record_id')
        private_key = data.get('private_key')
        
        if not record_id or not private_key:
            return jsonify({
                'success': False,
                'error': 'Missing required fields: record_id, private_key'
            }), 400
        
        print(f"\n🔓 API: Decrypting record {record_id}...")
        
        # Retrieve encrypted data from blockchain
        blockchain_data = blockchain.retrieve_encrypted_data(record_id)
        
        # Decrypt the message
        decrypted_message = crypto.decrypt_message(
            private_key,
            blockchain_data['kyber_ciphertext'],
            blockchain_data['aes_ciphertext']
        )
        
        return jsonify({
            'success': True,
            'message': decrypted_message,
            'record_id': record_id
        })
    
    except Exception as e:
        print(f"❌ Error decrypting message: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/records/count', methods=['GET'])
def get_record_count():
    """Get total number of records on blockchain"""
    try:
        count = blockchain.get_total_records()
        return jsonify({
            'success': True,
            'count': count
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/records/<int:record_id>', methods=['GET'])
def get_record(record_id):
    """Get encrypted record from blockchain (without decrypting)"""
    try:
        data = blockchain.retrieve_encrypted_data(record_id)
        return jsonify(data)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    print(f"\n🌐 Starting server on http://127.0.0.1:{port}")
    print("📡 API Endpoints:")
    print("   GET  /health")
    print("   POST /api/generate-keys")
    print("   POST /api/encrypt")
    print("   POST /api/decrypt")
    print("   GET  /api/records/count")
    print("   GET  /api/records/<id>")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=port)