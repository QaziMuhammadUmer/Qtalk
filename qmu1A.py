"""
================================================================================
QMU1A ENCRYPTION MODULE - Custom Encryption for Secure Chat
================================================================================
This module implements the "qmu1A" custom encryption algorithm.
It uses XOR encryption with key derivation and salt for security.

Features:
1. Key Derivation - Generates a secure key from a password
2. Salt Generation - Random salt makes each encryption unique
3. XOR Encryption - Simple but effective encryption using XOR
4. HMAC - Hash-based Message Authentication Code for integrity
5. Secure Tunnel - Wraps everything together for secure communication

How it works:
1. To encrypt: Generate salt -> Derive key -> XOR encrypt -> Add HMAC
2. To decrypt: Extract salt -> Derive key -> Verify HMAC -> XOR decrypt
================================================================================
"""

import os       # For generating random bytes
import struct   # For packing/unpacking binary data
import time     # For timestamps
import hashlib  # For SHA-256 hashing
import json     # For encoding/decoding messages


# ==============================================================================
# CONSTANTS
# ==============================================================================

# Size of the salt in bytes (16 bytes = 128 bits)
SALT_SIZE = 16

# Size of the HMAC in bytes (32 bytes = 256 bits for SHA-256)
HMAC_SIZE = 32

# Size of the length field in bytes (4 bytes = max 4GB message)
LENGTH_SIZE = 4

# Default shared secret key (in real apps, use key exchange!)
DEFAULT_SECRET_KEY = "qmu1A_secret_2024"


# ==============================================================================
# PART 1: KEY DERIVATION
# ==============================================================================
# Key derivation creates a secure key from a password.
# We use a simple but effective method here.

def derive_key(password, salt, key_length=32):
    """
    Derive a cryptographic key from a password and salt.
    
    This is a simple key derivation function. In production,
    you would use PBKDF2, scrypt, or argon2 for better security.
    
    Parameters:
        password: The shared secret password (string)
        salt: Random bytes to make the key unique
        key_length: How long the key should be (default 32 bytes)
    
    Returns:
        A key of the specified length (bytes)
    """
    # Step 1: Combine password and salt
    # This makes the key different even with the same password
    if isinstance(password, str):
        password_bytes = password.encode('utf-8')
    else:
        password_bytes = password
    
    if isinstance(salt, str):
        salt_bytes = salt.encode('utf-8')
    else:
        salt_bytes = salt
    
    combined = password_bytes + salt_bytes
    
    # Step 2: Hash the combined value multiple times
    # This makes it harder to brute force
    result = combined
    
    # We'll hash it 1000 times to slow down brute force attacks
    for i in range(1000):
        # Create a SHA-256 hash
        hasher = hashlib.sha256()
        hasher.update(result)
        result = hasher.digest()
    
    # Step 3: If we need more bytes, extend by hashing again
    key = result
    
    while len(key) < key_length:
        hasher = hashlib.sha256()
        hasher.update(key + combined)
        key = key + hasher.digest()
    
    # Return exactly the number of bytes requested
    return key[:key_length]


# ==============================================================================
# PART 2: SALT GENERATION
# ==============================================================================
# Salt is random data that makes each encryption unique.

def generate_salt():
    """
    Generate a random salt for encryption.
    
    Returns:
        Random bytes of SALT_SIZE length
    """
    # os.urandom generates cryptographically secure random bytes
    return os.urandom(SALT_SIZE)


# ==============================================================================
# PART 3: XOR ENCRYPTION
# ==============================================================================
# XOR is the heart of our encryption.
# XOR has a nice property: A XOR B = C, and C XOR B = A
# So the same operation encrypts and decrypts!

def xor_bytes(data, key):
    """
    XOR each byte of data with the corresponding byte of the key.
    If the key is shorter than the data, we repeat the key.
    
    Parameters:
        data: The bytes to encrypt/decrypt
        key: The key bytes
    
    Returns:
        The XOR-ed result as bytes
    """
    # Make sure we're working with bytes
    if isinstance(data, str):
        data = data.encode('utf-8')
    
    result = []
    key_length = len(key)
    
    for i in range(len(data)):
        # Get the byte at position i
        data_byte = data[i]
        
        # Get the corresponding key byte (wrap around if needed)
        key_byte = key[i % key_length]
        
        # XOR them together
        result_byte = data_byte ^ key_byte
        
        result.append(result_byte)
    
    return bytes(result)


# ==============================================================================
# PART 4: HMAC (Hash-based Message Authentication Code)
# ==============================================================================
# HMAC ensures the message hasn't been tampered with.
# It's like a signature that proves the message is genuine.

def compute_hmac(data, key):
    """
    Compute an HMAC for the given data using the given key.
    
    This uses a simple HMAC construction:
    HMAC = HASH(key XOR opad || HASH(key XOR ipad || message))
    
    Parameters:
        data: The data to authenticate (bytes)
        key: The secret key (bytes)
    
    Returns:
        The HMAC as bytes (32 bytes for SHA-256)
    """
    if isinstance(data, str):
        data = data.encode('utf-8')
    
    if isinstance(key, str):
        key = key.encode('utf-8')
    
    # Pad the key to 64 bytes (block size for SHA-256)
    if len(key) > 64:
        # If key is too long, hash it first
        hasher = hashlib.sha256()
        hasher.update(key)
        key = hasher.digest()
    
    # Pad to 64 bytes with zeros
    key = key + bytes(64 - len(key))
    
    # Create the inner and outer padding
    # Inner pad: key XOR with 0x36 repeated
    # Outer pad: key XOR with 0x5c repeated
    inner_pad = bytes([b ^ 0x36 for b in key])
    outer_pad = bytes([b ^ 0x5c for b in key])
    
    # Inner hash: HASH(inner_pad || message)
    inner_hasher = hashlib.sha256()
    inner_hasher.update(inner_pad + data)
    inner_hash = inner_hasher.digest()
    
    # Outer hash: HASH(outer_pad || inner_hash)
    outer_hasher = hashlib.sha256()
    outer_hasher.update(outer_pad + inner_hash)
    
    return outer_hasher.digest()


def verify_hmac(data, key, expected_hmac):
    """
    Verify that the HMAC matches the data.
    
    Parameters:
        data: The data that was signed
        key: The secret key
        expected_hmac: The HMAC to verify against
    
    Returns:
        True if HMAC is valid, False otherwise
    """
    computed = compute_hmac(data, key)
    
    # Use constant-time comparison to prevent timing attacks
    if len(computed) != len(expected_hmac):
        return False
    
    result = 0
    for i in range(len(computed)):
        result = result | (computed[i] ^ expected_hmac[i])
    
    return result == 0


# ==============================================================================
# PART 5: HIGH-LEVEL ENCRYPT/DECRYPT FUNCTIONS
# ==============================================================================
# These functions combine all the pieces for easy use.

def encrypt(plaintext, password=DEFAULT_SECRET_KEY):
    """
    Encrypt a message using the qmu1A algorithm.
    
    Steps:
    1. Generate random salt
    2. Derive key from password and salt
    3. Convert plaintext to bytes
    4. XOR encrypt the plaintext
    5. Compute HMAC for integrity
    6. Package everything together
    
    Parameters:
        plaintext: The message to encrypt (string or bytes)
        password: The shared secret (default: DEFAULT_SECRET_KEY)
    
    Returns:
        Encrypted packet (bytes): salt + hmac + length + encrypted_data
    """
    # Step 1: Generate random salt
    salt = generate_salt()
    
    # Step 2: Derive the encryption key
    key = derive_key(password, salt)
    
    # Step 3: Convert plaintext to bytes
    if isinstance(plaintext, str):
        plaintext_bytes = plaintext.encode('utf-8')
    else:
        plaintext_bytes = plaintext
    
    # Step 4: XOR encrypt
    encrypted_data = xor_bytes(plaintext_bytes, key)
    
    # Step 5: Compute HMAC over salt + encrypted_data
    hmac_data = salt + encrypted_data
    hmac = compute_hmac(hmac_data, key)
    
    # Step 6: Pack the length (4 bytes, big-endian)
    length = len(encrypted_data)
    length_bytes = struct.pack('>I', length)  # >I = big-endian unsigned int
    
    # Step 7: Build the final packet
    # Format: SALT (16) + HMAC (32) + LENGTH (4) + DATA (variable)
    packet = salt + hmac + length_bytes + encrypted_data
    
    return packet


def decrypt(packet, password=DEFAULT_SECRET_KEY):
    """
    Decrypt a message using the qmu1A algorithm.
    
    Steps:
    1. Extract salt, hmac, length, and encrypted data
    2. Derive key from password and salt
    3. Verify HMAC
    4. XOR decrypt
    5. Return plaintext
    
    Parameters:
        packet: The encrypted packet (bytes)
        password: The shared secret (default: DEFAULT_SECRET_KEY)
    
    Returns:
        The decrypted message (string), or None if decryption fails
    """
    # Step 1: Check minimum packet size
    min_size = SALT_SIZE + HMAC_SIZE + LENGTH_SIZE
    if len(packet) < min_size:
        print("Error: Packet too small")
        return None
    
    # Step 2: Extract the components
    salt = packet[0:SALT_SIZE]
    received_hmac = packet[SALT_SIZE:SALT_SIZE + HMAC_SIZE]
    length_bytes = packet[SALT_SIZE + HMAC_SIZE:SALT_SIZE + HMAC_SIZE + LENGTH_SIZE]
    encrypted_data = packet[SALT_SIZE + HMAC_SIZE + LENGTH_SIZE:]
    
    # Step 3: Unpack the length
    length = struct.unpack('>I', length_bytes)[0]
    
    # Verify the length matches
    if len(encrypted_data) != length:
        print("Error: Length mismatch")
        return None
    
    # Step 4: Derive the key
    key = derive_key(password, salt)
    
    # Step 5: Verify HMAC
    hmac_data = salt + encrypted_data
    if not verify_hmac(hmac_data, key, received_hmac):
        print("Error: HMAC verification failed - message may be tampered!")
        return None
    
    # Step 6: XOR decrypt
    plaintext_bytes = xor_bytes(encrypted_data, key)
    
    # Step 7: Convert to string
    try:
        plaintext = plaintext_bytes.decode('utf-8')
        return plaintext
    except UnicodeDecodeError:
        # If it's not text, return raw bytes
        return plaintext_bytes


# ==============================================================================
# PART 6: SECURE TUNNEL CLASS
# ==============================================================================
# The SecureTunnel class provides a convenient wrapper for sending
# and receiving encrypted messages over a network.

class SecureTunnel:
    """
    A secure tunnel for encrypted communication.
    Wraps a socket connection with encryption and integrity checking.
    """
    
    def __init__(self, socket, secret_key=DEFAULT_SECRET_KEY):
        """
        Create a new SecureTunnel.
        
        Parameters:
            socket: The network socket to wrap
            secret_key: The shared secret for encryption
        """
        self.socket = socket
        self.secret_key = secret_key
    
    def send(self, message):
        """
        Encrypt and send a message.
        
        Parameters:
            message: The message to send (string or dict)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # If message is a dict, convert to JSON
            if isinstance(message, dict):
                message = json.dumps(message)
            
            # Encrypt the message
            encrypted_packet = encrypt(message, self.secret_key)
            
            # First, send the total packet length (4 bytes)
            packet_length = len(encrypted_packet)
            length_bytes = struct.pack('>I', packet_length)
            
            # Send length + packet
            self.socket.sendall(length_bytes + encrypted_packet)
            
            return True
        
        except Exception as e:
            print(f"Error sending message: {e}")
            return False
    
    def receive(self):
        """
        Receive and decrypt a message.
        
        Returns:
            The decrypted message (string), or None if failed
        """
        try:
            # First, receive the packet length
            length_bytes = self._receive_exactly(4)
            if length_bytes is None:
                return None
            
            packet_length = struct.unpack('>I', length_bytes)[0]
            
            # Now receive the encrypted packet
            encrypted_packet = self._receive_exactly(packet_length)
            if encrypted_packet is None:
                return None
            
            # Decrypt and return
            decrypted = decrypt(encrypted_packet, self.secret_key)
            
            return decrypted
        
        except Exception as e:
            print(f"Error receiving message: {e}")
            return None
    
    def _receive_exactly(self, num_bytes):
        """
        Helper to receive exactly the specified number of bytes.
        
        Parameters:
            num_bytes: How many bytes to receive
        
        Returns:
            The received bytes, or None if connection closed
        """
        data = b''
        
        while len(data) < num_bytes:
            remaining = num_bytes - len(data)
            chunk = self.socket.recv(remaining)
            
            if not chunk:
                # Connection closed
                return None
            
            data = data + chunk
        
        return data
    
    def close(self):
        """
        Close the tunnel and underlying socket.
        """
        try:
            self.socket.close()
        except:
            pass


# ==============================================================================
# PART 7: MESSAGE HELPER FUNCTIONS
# ==============================================================================
# These help format messages for the chat protocol.

def create_message(msg_type, sender, content):
    """
    Create a standardized message dictionary.
    
    Parameters:
        msg_type: Type of message ('message', 'login', 'logout', 'users', 'ping')
        sender: Who is sending the message
        content: The message content
    
    Returns:
        A dictionary with all message fields
    """
    return {
        'type': msg_type,
        'sender': sender,
        'content': content,
        'timestamp': int(time.time())
    }


def parse_message(message_string):
    """
    Parse a message string back into a dictionary.
    
    Parameters:
        message_string: JSON string of the message
    
    Returns:
        Dictionary, or None if parsing fails
    """
    try:
        return json.loads(message_string)
    except json.JSONDecodeError:
        return None


# ==============================================================================
# PART 8: TEST FUNCTIONS
# ==============================================================================

def test_encryption():
    """
    Test all encryption functions.
    """
    print("=" * 60)
    print("TESTING QMU1A ENCRYPTION MODULE")
    print("=" * 60)
    
    # Test 1: Basic encryption/decryption
    print("\n--- Test 1: Basic Encryption/Decryption ---")
    original = "Hello, this is a secret message!"
    print(f"Original: {original}")
    
    encrypted = encrypt(original)
    print(f"Encrypted (hex): {encrypted.hex()[:80]}...")
    print(f"Encrypted length: {len(encrypted)} bytes")
    
    decrypted = decrypt(encrypted)
    print(f"Decrypted: {decrypted}")
    
    if original == decrypted:
        print("[PASS] Test PASSED!")
    else:
        print("[FAIL] Test FAILED!")
    
    # Test 2: Same message encrypts differently (due to salt)
    print("\n--- Test 2: Salt Makes Each Encryption Unique ---")
    encrypted1 = encrypt("Same message")
    encrypted2 = encrypt("Same message")
    
    if encrypted1 != encrypted2:
        print("[PASS] Different ciphertexts for same plaintext (GOOD!)")
    else:
        print("[FAIL] Same ciphertext - salt not working!")
    
    # Test 3: Tampered message fails
    print("\n--- Test 3: Tamper Detection ---")
    encrypted = encrypt("Important message")
    
    # Tamper with the encrypted data
    tampered = bytearray(encrypted)
    tampered[-1] = tampered[-1] ^ 0xFF  # Flip bits in last byte
    tampered = bytes(tampered)
    
    decrypted = decrypt(tampered)
    if decrypted is None:
        print("[PASS] Tampered message detected and rejected!")
    else:
        print("[FAIL] Tampered message was not detected!")
    
    # Test 4: Custom password
    print("\n--- Test 4: Custom Password ---")
    password = "my_super_secret_password"
    message = "This uses a custom password"
    
    encrypted = encrypt(message, password)
    decrypted = decrypt(encrypted, password)
    
    if message == decrypted:
        print("[PASS] Custom password works!")
    else:
        print("[FAIL] Custom password failed!")
    
    # Wrong password should fail
    wrong_decrypted = decrypt(encrypted, "wrong_password")
    if wrong_decrypted is None:
        print("[PASS] Wrong password correctly rejected!")
    else:
        print("[FAIL] Wrong password was accepted!")
    
    # Test 5: Message creation and parsing
    print("\n--- Test 5: Message Protocol ---")
    msg = create_message('message', 'Alice', 'Hello Bob!')
    print(f"Created message: {msg}")
    
    json_msg = json.dumps(msg)
    parsed = parse_message(json_msg)
    print(f"Parsed message: {parsed}")
    
    if parsed['sender'] == 'Alice' and parsed['content'] == 'Hello Bob!':
        print("[PASS] Message protocol works!")
    else:
        print("[FAIL] Message protocol failed!")
    
    # Test 6: JSON message encryption
    print("\n--- Test 6: JSON Message Encryption ---")
    msg = create_message('message', 'Bob', 'Hello everyone!')
    json_string = json.dumps(msg)
    
    encrypted = encrypt(json_string)
    decrypted = decrypt(encrypted)
    parsed = parse_message(decrypted)
    
    print(f"Original sender: {msg['sender']}")
    print(f"Decrypted sender: {parsed['sender']}")
    
    if parsed['sender'] == msg['sender'] and parsed['content'] == msg['content']:
        print("[PASS] JSON message encryption works!")
    else:
        print("[FAIL] JSON message encryption failed!")
    
    print("\n" + "=" * 60)
    print("ALL ENCRYPTION TESTS COMPLETED!")
    print("=" * 60)


# Run tests if this file is run directly
if __name__ == "__main__":
    test_encryption()
