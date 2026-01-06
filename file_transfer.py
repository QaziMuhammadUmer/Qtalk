"""
================================================================================
FILE_TRANSFER.PY - FTP and SFTP File Transfer Module
================================================================================
This module handles file transfers using FTP and SFTP protocols.
Users can choose which protocol to use at runtime.

Features:
1. FTP Transfer - Standard File Transfer Protocol
2. SFTP Transfer - Secure File Transfer Protocol (SSH-based)
3. File Size Limit - Maximum 5MB per file
4. Cross-platform - Works on Windows 10 and Kali Linux

Requirements:
    - paramiko (for SFTP): pip install paramiko
    - ftplib (built-in Python)
================================================================================
"""

import os           # For file operations
import io           # For byte streams
import socket       # For network operations
import threading    # For progress updates
import time         # For timestamps
import base64       # For encoding file data

# Import ftplib for FTP (built into Python)
from ftplib import FTP

# Try to import paramiko for SFTP
# If not available, SFTP will be disabled
try:
    import paramiko
    SFTP_AVAILABLE = True
except ImportError:
    SFTP_AVAILABLE = False
    print("[WARNING] paramiko not installed. SFTP will not be available.")
    print("Install with: pip install paramiko")


# ==============================================================================
# CONSTANTS
# ==============================================================================

# Maximum file size in bytes (5 MB = 5 * 1024 * 1024 bytes)
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

# Buffer size for file transfer
BUFFER_SIZE = 8192  # 8 KB chunks


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def get_file_size(file_path):
    """
    Get the size of a file in bytes.
    
    Parameters:
        file_path: Path to the file
        
    Returns:
        File size in bytes, or -1 if file doesn't exist
    """
    try:
        return os.path.getsize(file_path)
    except OSError:
        return -1


def format_file_size(size_bytes):
    """
    Format file size in human-readable format.
    
    Parameters:
        size_bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"


def validate_file_size(file_path):
    """
    Check if a file is within the size limit.
    
    Parameters:
        file_path: Path to the file
        
    Returns:
        Tuple of (is_valid, message)
    """
    size = get_file_size(file_path)
    
    if size < 0:
        return False, "File not found"
    
    if size > MAX_FILE_SIZE:
        return False, f"File too large ({format_file_size(size)}). Maximum is {format_file_size(MAX_FILE_SIZE)}"
    
    if size == 0:
        return False, "File is empty"
    
    return True, f"File size: {format_file_size(size)}"


def get_file_name(file_path):
    """
    Extract just the filename from a path.
    
    Parameters:
        file_path: Full path to the file
        
    Returns:
        Just the filename
    """
    return os.path.basename(file_path)


# ==============================================================================
# FTP FILE TRANSFER CLASS
# ==============================================================================

class FTPTransfer:
    """
    Handle file transfers using FTP protocol.
    FTP is simpler but NOT encrypted - data is sent in plain text.
    """
    
    def __init__(self, host, port=21, username='anonymous', password=''):
        """
        Initialize FTP connection settings.
        
        Parameters:
            host: FTP server hostname/IP
            port: FTP port (default 21)
            username: FTP username (default 'anonymous')
            password: FTP password (default empty)
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.ftp = None
        self.connected = False
    
    def connect(self):
        """
        Connect to the FTP server.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Create FTP connection
            self.ftp = FTP()
            self.ftp.connect(self.host, self.port, timeout=30)
            
            # Login
            self.ftp.login(self.username, self.password)
            
            self.connected = True
            return True, f"Connected to FTP server {self.host}:{self.port}"
        
        except Exception as e:
            self.connected = False
            return False, f"FTP connection failed: {str(e)}"
    
    def disconnect(self):
        """
        Disconnect from the FTP server.
        """
        if self.ftp and self.connected:
            try:
                self.ftp.quit()
            except:
                try:
                    self.ftp.close()
                except:
                    pass
        self.connected = False
    
    def upload_file(self, local_path, remote_path=None, progress_callback=None):
        """
        Upload a file to the FTP server.
        
        Parameters:
            local_path: Path to the local file
            remote_path: Path on the server (default: same filename)
            progress_callback: Function to call with progress updates
                              Signature: callback(bytes_sent, total_bytes)
        
        Returns:
            Tuple of (success, message)
        """
        # Validate file size first
        is_valid, message = validate_file_size(local_path)
        if not is_valid:
            return False, message
        
        # Get file info
        file_name = get_file_name(local_path)
        file_size = get_file_size(local_path)
        
        if remote_path is None:
            remote_path = file_name
        
        try:
            # Open the local file in binary read mode
            with open(local_path, 'rb') as local_file:
                # Track bytes sent for progress
                bytes_sent = [0]  # Use list to allow modification in nested function
                
                def callback(data):
                    """Called for each block sent."""
                    bytes_sent[0] = bytes_sent[0] + len(data)
                    if progress_callback:
                        progress_callback(bytes_sent[0], file_size)
                
                # Upload the file
                # STOR command stores a file on the server
                self.ftp.storbinary(f'STOR {remote_path}', local_file, blocksize=BUFFER_SIZE, callback=callback)
            
            return True, f"Uploaded {file_name} ({format_file_size(file_size)}) successfully"
        
        except Exception as e:
            return False, f"Upload failed: {str(e)}"
    
    def download_file(self, remote_path, local_path=None, progress_callback=None):
        """
        Download a file from the FTP server.
        
        Parameters:
            remote_path: Path on the server
            local_path: Path to save locally (default: same filename)
            progress_callback: Function to call with progress updates
        
        Returns:
            Tuple of (success, message)
        """
        file_name = get_file_name(remote_path)
        
        if local_path is None:
            local_path = file_name
        
        try:
            # Get the file size on the server
            try:
                file_size = self.ftp.size(remote_path)
            except:
                file_size = 0  # Size not available
            
            # Check file size limit
            if file_size > MAX_FILE_SIZE:
                return False, f"File too large ({format_file_size(file_size)})"
            
            # Track bytes received
            bytes_received = [0]
            
            # Open local file for writing
            with open(local_path, 'wb') as local_file:
                def callback(data):
                    """Called for each block received."""
                    local_file.write(data)
                    bytes_received[0] = bytes_received[0] + len(data)
                    if progress_callback and file_size > 0:
                        progress_callback(bytes_received[0], file_size)
                
                # Download the file
                # RETR command retrieves a file from the server
                self.ftp.retrbinary(f'RETR {remote_path}', callback, blocksize=BUFFER_SIZE)
            
            return True, f"Downloaded {file_name} ({format_file_size(bytes_received[0])}) successfully"
        
        except Exception as e:
            return False, f"Download failed: {str(e)}"
    
    def list_files(self, path='.'):
        """
        List files in a directory on the FTP server.
        
        Parameters:
            path: Directory path (default: current directory)
        
        Returns:
            Tuple of (success, list_or_message)
        """
        try:
            files = self.ftp.nlst(path)
            return True, files
        except Exception as e:
            return False, f"Failed to list files: {str(e)}"


# ==============================================================================
# SFTP FILE TRANSFER CLASS
# ==============================================================================

class SFTPTransfer:
    """
    Handle file transfers using SFTP protocol.
    SFTP is secure - all data is encrypted via SSH.
    """
    
    def __init__(self, host, port=22, username='', password='', key_file=None):
        """
        Initialize SFTP connection settings.
        
        Parameters:
            host: SFTP server hostname/IP
            port: SFTP port (default 22)
            username: SSH username
            password: SSH password
            key_file: Path to SSH private key file (optional)
        """
        if not SFTP_AVAILABLE:
            raise ImportError("paramiko is required for SFTP. Install with: pip install paramiko")
        
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.key_file = key_file
        self.transport = None
        self.sftp = None
        self.connected = False
    
    def connect(self):
        """
        Connect to the SFTP server.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Create SSH transport
            self.transport = paramiko.Transport((self.host, self.port))
            
            # Authenticate
            if self.key_file:
                # Use key file authentication
                private_key = paramiko.RSAKey.from_private_key_file(self.key_file)
                self.transport.connect(username=self.username, pkey=private_key)
            else:
                # Use password authentication
                self.transport.connect(username=self.username, password=self.password)
            
            # Create SFTP client
            self.sftp = paramiko.SFTPClient.from_transport(self.transport)
            
            self.connected = True
            return True, f"Connected to SFTP server {self.host}:{self.port}"
        
        except Exception as e:
            self.connected = False
            return False, f"SFTP connection failed: {str(e)}"
    
    def disconnect(self):
        """
        Disconnect from the SFTP server.
        """
        if self.sftp:
            try:
                self.sftp.close()
            except:
                pass
        
        if self.transport:
            try:
                self.transport.close()
            except:
                pass
        
        self.connected = False
    
    def upload_file(self, local_path, remote_path=None, progress_callback=None):
        """
        Upload a file to the SFTP server.
        
        Parameters:
            local_path: Path to the local file
            remote_path: Path on the server (default: same filename)
            progress_callback: Function to call with progress updates
                              Signature: callback(bytes_sent, total_bytes)
        
        Returns:
            Tuple of (success, message)
        """
        # Validate file size first
        is_valid, message = validate_file_size(local_path)
        if not is_valid:
            return False, message
        
        # Get file info
        file_name = get_file_name(local_path)
        file_size = get_file_size(local_path)
        
        if remote_path is None:
            remote_path = file_name
        
        try:
            # Define progress callback for paramiko
            def sftp_callback(bytes_transferred, total_bytes):
                if progress_callback:
                    progress_callback(bytes_transferred, total_bytes)
            
            # Upload the file
            self.sftp.put(local_path, remote_path, callback=sftp_callback)
            
            return True, f"Uploaded {file_name} ({format_file_size(file_size)}) successfully via SFTP"
        
        except Exception as e:
            return False, f"SFTP upload failed: {str(e)}"
    
    def download_file(self, remote_path, local_path=None, progress_callback=None):
        """
        Download a file from the SFTP server.
        
        Parameters:
            remote_path: Path on the server
            local_path: Path to save locally (default: same filename)
            progress_callback: Function to call with progress updates
        
        Returns:
            Tuple of (success, message)
        """
        file_name = get_file_name(remote_path)
        
        if local_path is None:
            local_path = file_name
        
        try:
            # Get file attributes (including size)
            file_stat = self.sftp.stat(remote_path)
            file_size = file_stat.st_size
            
            # Check file size limit
            if file_size > MAX_FILE_SIZE:
                return False, f"File too large ({format_file_size(file_size)})"
            
            # Define progress callback
            def sftp_callback(bytes_transferred, total_bytes):
                if progress_callback:
                    progress_callback(bytes_transferred, total_bytes)
            
            # Download the file
            self.sftp.get(remote_path, local_path, callback=sftp_callback)
            
            return True, f"Downloaded {file_name} ({format_file_size(file_size)}) successfully via SFTP"
        
        except Exception as e:
            return False, f"SFTP download failed: {str(e)}"
    
    def list_files(self, path='.'):
        """
        List files in a directory on the SFTP server.
        
        Parameters:
            path: Directory path (default: current directory)
        
        Returns:
            Tuple of (success, list_or_message)
        """
        try:
            files = self.sftp.listdir(path)
            return True, files
        except Exception as e:
            return False, f"Failed to list files: {str(e)}"


# ==============================================================================
# FILE TRANSFER MANAGER
# ==============================================================================

class FileTransferManager:
    """
    High-level manager for file transfers.
    Provides a unified interface for both FTP and SFTP.
    """
    
    def __init__(self):
        """
        Initialize the file transfer manager.
        """
        self.current_protocol = None  # 'ftp' or 'sftp'
        self.transfer_client = None
        self.connected = False
    
    def connect(self, protocol, host, port=None, username='', password='', key_file=None):
        """
        Connect to a server using the specified protocol.
        
        Parameters:
            protocol: 'ftp' or 'sftp'
            host: Server hostname/IP
            port: Server port (default: 21 for FTP, 22 for SFTP)
            username: Login username
            password: Login password
            key_file: SSH key file path (SFTP only)
        
        Returns:
            Tuple of (success, message)
        """
        # Disconnect any existing connection
        self.disconnect()
        
        # Set default port based on protocol
        if port is None:
            if protocol.lower() == 'ftp':
                port = 21
            else:
                port = 22
        
        # Create the appropriate client
        protocol = protocol.lower()
        
        if protocol == 'ftp':
            self.transfer_client = FTPTransfer(host, port, username, password)
            self.current_protocol = 'ftp'
        
        elif protocol == 'sftp':
            if not SFTP_AVAILABLE:
                return False, "SFTP not available. Install paramiko: pip install paramiko"
            self.transfer_client = SFTPTransfer(host, port, username, password, key_file)
            self.current_protocol = 'sftp'
        
        else:
            return False, f"Unknown protocol: {protocol}. Use 'ftp' or 'sftp'"
        
        # Connect
        success, message = self.transfer_client.connect()
        self.connected = success
        
        return success, message
    
    def disconnect(self):
        """
        Disconnect from the current server.
        """
        if self.transfer_client:
            self.transfer_client.disconnect()
        self.transfer_client = None
        self.current_protocol = None
        self.connected = False
    
    def upload(self, local_path, remote_path=None, progress_callback=None):
        """
        Upload a file using the current connection.
        
        Parameters:
            local_path: Path to local file
            remote_path: Path on server (optional)
            progress_callback: Progress callback function
        
        Returns:
            Tuple of (success, message)
        """
        if not self.connected:
            return False, "Not connected to any server"
        
        return self.transfer_client.upload_file(local_path, remote_path, progress_callback)
    
    def download(self, remote_path, local_path=None, progress_callback=None):
        """
        Download a file using the current connection.
        
        Parameters:
            remote_path: Path on server
            local_path: Path to save locally (optional)
            progress_callback: Progress callback function
        
        Returns:
            Tuple of (success, message)
        """
        if not self.connected:
            return False, "Not connected to any server"
        
        return self.transfer_client.download_file(remote_path, local_path, progress_callback)
    
    def list_files(self, path='.'):
        """
        List files on the server.
        
        Returns:
            Tuple of (success, list_or_message)
        """
        if not self.connected:
            return False, "Not connected to any server"
        
        return self.transfer_client.list_files(path)
    
    def get_protocol(self):
        """
        Get the current protocol in use.
        
        Returns:
            'ftp', 'sftp', or None
        """
        return self.current_protocol
    
    def is_connected(self):
        """
        Check if connected to a server.
        
        Returns:
            True if connected, False otherwise
        """
        return self.connected


# ==============================================================================
# PEER-TO-PEER FILE TRANSFER (For Chat Integration)
# ==============================================================================

class P2PFileTransfer:
    """
    Simple peer-to-peer file transfer for the chat system.
    Uses the existing encrypted tunnel for secure file transfer.
    Files are encoded in base64 and sent as special messages.
    """
    
    def __init__(self, secure_tunnel):
        """
        Initialize P2P file transfer.
        
        Parameters:
            secure_tunnel: The SecureTunnel instance from qmu1A
        """
        self.secure_tunnel = secure_tunnel
    
    def send_file(self, file_path, recipient=None, progress_callback=None):
        """
        Send a file through the chat tunnel.
        
        Parameters:
            file_path: Path to the file to send
            recipient: Who to send to (None = broadcast)
            progress_callback: Progress callback function
        
        Returns:
            Tuple of (success, message)
        """
        # Validate file size
        is_valid, message = validate_file_size(file_path)
        if not is_valid:
            return False, message
        
        try:
            file_name = get_file_name(file_path)
            file_size = get_file_size(file_path)
            
            # Read the file
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Encode as base64 for safe transmission
            encoded_data = base64.b64encode(file_data).decode('ascii')
            
            # Create file transfer message
            file_message = {
                'type': 'file',
                'filename': file_name,
                'filesize': file_size,
                'data': encoded_data,
                'recipient': recipient,
                'timestamp': int(time.time())
            }
            
            # Send through secure tunnel
            import json
            self.secure_tunnel.send(json.dumps(file_message))
            
            if progress_callback:
                progress_callback(file_size, file_size)  # 100% complete
            
            return True, f"Sent {file_name} ({format_file_size(file_size)})"
        
        except Exception as e:
            return False, f"Failed to send file: {str(e)}"
    
    @staticmethod
    def receive_file(file_message, save_dir='.'):
        """
        Save a received file.
        
        Parameters:
            file_message: The file message dictionary
            save_dir: Directory to save the file
        
        Returns:
            Tuple of (success, message, file_path)
        """
        try:
            file_name = file_message.get('filename', 'received_file')
            file_size = file_message.get('filesize', 0)
            encoded_data = file_message.get('data', '')
            
            # Decode the file data
            file_data = base64.b64decode(encoded_data)
            
            # Create save path
            save_path = os.path.join(save_dir, file_name)
            
            # Handle duplicate filenames
            if os.path.exists(save_path):
                base, ext = os.path.splitext(file_name)
                counter = 1
                while os.path.exists(save_path):
                    save_path = os.path.join(save_dir, f"{base}_{counter}{ext}")
                    counter = counter + 1
            
            # Write the file
            with open(save_path, 'wb') as f:
                f.write(file_data)
            
            return True, f"Received {file_name} ({format_file_size(file_size)})", save_path
        
        except Exception as e:
            return False, f"Failed to save file: {str(e)}", None


# ==============================================================================
# TEST FUNCTIONS
# ==============================================================================

def test_file_transfer():
    """
    Test file transfer functionality.
    """
    print("=" * 60)
    print("TESTING FILE TRANSFER MODULE")
    print("=" * 60)
    
    # Test 1: File size validation
    print("\n--- Test 1: File Size Limit ---")
    print(f"Maximum file size: {format_file_size(MAX_FILE_SIZE)}")
    print(f"SFTP available: {SFTP_AVAILABLE}")
    
    # Test 2: File size formatting
    print("\n--- Test 2: File Size Formatting ---")
    print(f"100 bytes = {format_file_size(100)}")
    print(f"1500 bytes = {format_file_size(1500)}")
    print(f"1500000 bytes = {format_file_size(1500000)}")
    print(f"5242880 bytes = {format_file_size(5242880)}")
    
    # Test 3: File manager creation
    print("\n--- Test 3: File Transfer Manager ---")
    manager = FileTransferManager()
    print(f"Created manager, connected: {manager.is_connected()}")
    print(f"Current protocol: {manager.get_protocol()}")
    
    print("\n" + "=" * 60)
    print("FILE TRANSFER MODULE TESTS COMPLETED!")
    print("=" * 60)
    print("\nNote: To test actual transfers, you need an FTP/SFTP server.")
    print("For SFTP, install paramiko: pip install paramiko")


# Run tests if this file is run directly
if __name__ == "__main__":
    test_file_transfer()
