"""
Simple test script to verify the API works end-to-end
"""

import requests
import json

API_URL = "http://127.0.0.1:5000"

print("=" * 70)
print("🧪 Testing Quantum-Resistant Data Vault API")
print("=" * 70)

# Test 1: Health Check
print("\n📝 Test 1: Health Check")
response = requests.get(f"{API_URL}/health")
print(f"✅ Status: {response.json()['status']}")

# Test 2: Generate Keys
print("\n📝 Test 2: Generate Key Pair")
response = requests.post(f"{API_URL}/api/generate-keys")
keys = response.json()
print(f"✅ Keys generated!")
print(f"   Public key (first 50 chars): {keys['public_key'][:50]}...")
print(f"   Private key (first 50 chars): {keys['private_key'][:50]}...")

# Test 3: Encrypt and Store
print("\n📝 Test 3: Encrypt and Store Message")
encrypt_data = {
    "recipient_public_key": keys['public_key'],
    "message": "Hello! This is a quantum-resistant encrypted message! 🔐",
    "recipient_address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
}
response = requests.post(f"{API_URL}/api/encrypt", json=encrypt_data)
encrypt_result = response.json()

# Debug: Print the actual response
if not encrypt_result.get('success'):
    print(f"❌ Encryption failed!")
    print(f"   Error: {encrypt_result.get('error', 'Unknown error')}")
    print("\n⚠️  Stopping tests due to encryption failure")
    exit(1)

print(f"✅ Message encrypted and stored!")
print(f"   Record ID: {encrypt_result['record_id']}")
print(f"   Transaction Hash: {encrypt_result['transaction_hash']}")

# Test 4: Decrypt
print("\n📝 Test 4: Decrypt Message")
decrypt_data = {
    "record_id": encrypt_result['record_id'],
    "private_key": keys['private_key']
}
response = requests.post(f"{API_URL}/api/decrypt", json=decrypt_data)
decrypt_result = response.json()
print(f"✅ Message decrypted!")
print(f"   Decrypted message: '{decrypt_result['message']}'")

# Verify
print("\n📝 Test 5: Verification")
if decrypt_result['message'] == encrypt_data['message']:
    print("✅ 🎉 SUCCESS! End-to-end encryption/decryption works!")
else:
    print("❌ FAILED! Messages don't match")

print("\n" + "=" * 70)
print("🎉 All API tests completed!")
print("=" * 70)