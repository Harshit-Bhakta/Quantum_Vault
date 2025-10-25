"""
Cryptographic utilities for quantum-resistant encryption
Uses CRYSTALS-Kyber for key encapsulation and AES-GCM for data encryption
"""

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
try:
    from kyber_py.kyber import Kyber512
    KYBER_AVAILABLE = True
    print("✅ Real Kyber512 loaded successfully!")
except ImportError:
    KYBER_AVAILABLE = False
    print("⚠️  Kyber not available")

import base64


class QuantumCrypto:
    """Handles quantum-resistant encryption using Kyber + AES"""

    def __init__(self):
        if not KYBER_AVAILABLE:
            raise ImportError("Kyber library is required but not installed")
        self.kyber = Kyber512

    def generate_keypair(self):
        """Generate a Kyber key pair (public key, private key)"""
        print("🔑 Generating Kyber512 key pair...")
        public_key, secret_key = self.kyber.keygen()
        return {
            'public_key': base64.b64encode(public_key).decode('utf-8'),
            'private_key': base64.b64encode(secret_key).decode('utf-8')
        }

    def encrypt_message(self, recipient_public_key_b64, message):
        """Encrypt a message using Kyber + AES-GCM hybrid encryption"""
        print("🔒 Encrypting message with Kyber512 + AES-GCM...")
        recipient_pk = base64.b64decode(recipient_public_key_b64)

        # Step 1: Kyber encapsulation (order corrected)
        shared_secret, kyber_ciphertext = self.kyber.encaps(recipient_pk)

        # Step 2: Hash the shared secret to get a 32-byte AES key
        aes_key = SHA256.new(shared_secret).digest()

        # Step 3: AES-GCM encryption
        cipher = AES.new(aes_key, AES.MODE_GCM)
        aes_ciphertext, tag = cipher.encrypt_and_digest(message.encode('utf-8'))
        aes_payload = cipher.nonce + tag + aes_ciphertext

        print("✅ Message encrypted successfully!")
        return {
            'kyber_ciphertext': base64.b64encode(kyber_ciphertext).decode('utf-8'),
            'aes_ciphertext': base64.b64encode(aes_payload).decode('utf-8')
        }

    def decrypt_message(self, recipient_private_key_b64, kyber_ciphertext_b64, aes_ciphertext_b64):
        """Decrypt a message using Kyber + AES-GCM hybrid decryption"""
        print("🔓 Decrypting message with Kyber512 + AES-GCM...")
        recipient_sk = base64.b64decode(recipient_private_key_b64)
        kyber_ciphertext = base64.b64decode(kyber_ciphertext_b64)
        aes_payload = base64.b64decode(aes_ciphertext_b64)

        # Step 1: Kyber decapsulation (argument order correct)
        shared_secret = self.kyber.decaps(recipient_sk, kyber_ciphertext)

        # Step 2: Hash the shared secret to get AES key
        aes_key = SHA256.new(shared_secret).digest()

        # Step 3: Extract AES-GCM components
        nonce = aes_payload[:16]
        tag = aes_payload[16:32]
        ciphertext = aes_payload[32:]

        # Step 4: AES-GCM decryption
        cipher = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ciphertext, tag).decode('utf-8')

        print("✅ Message decrypted successfully!")
        return plaintext


# --------------------- TEST ---------------------
if __name__ == "__main__":
    print("=" * 70)
    print("🧪 Testing REAL Quantum-Resistant Encryption (Kyber512 + AES-GCM)")
    print("=" * 70)

    crypto = QuantumCrypto()

    # Test 1: Generate keys
    print("\n📝 Test 1: Key Generation")
    bob_keys = crypto.generate_keypair()
    print(f"✅ Generated Kyber512 keys")
    print(f"   Public key length: {len(bob_keys['public_key'])} chars")
    print(f"   Private key length: {len(bob_keys['private_key'])} chars")

    # Test 2: Encrypt a message
    print("\n📝 Test 2: Encryption")
    secret_message = "Hello Bob! This is a REAL quantum-resistant message using Kyber512! 🔐🚀"
    encrypted = crypto.encrypt_message(bob_keys['public_key'], secret_message)
    print(f"✅ Encrypted message")
    print(f"   Kyber ciphertext length: {len(encrypted['kyber_ciphertext'])} chars")
    print(f"   AES ciphertext length: {len(encrypted['aes_ciphertext'])} chars")

    # Test 3: Decrypt the message
    print("\n📝 Test 3: Decryption")
    decrypted = crypto.decrypt_message(
        bob_keys['private_key'],
        encrypted['kyber_ciphertext'],
        encrypted['aes_ciphertext']
    )
    print(f"✅ Decrypted message: '{decrypted}'")

    # Verification
    print("\n📝 Test 4: Verification")
    if secret_message == decrypted:
        print("✅ 🎉 SUCCESS! Original and decrypted messages match!")
    else:
        print("❌ FAILED! Messages don't match")
        print(f"   Original:  {secret_message}")
        print(f"   Decrypted: {decrypted}")

    print("\n" + "=" * 70)
    print("🎉 All tests completed with REAL Kyber512 implementation!")
    print("=" * 70)
