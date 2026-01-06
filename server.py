"""
================================================================================
SERVER.PY - Multi-Client Encrypted Chat Server
================================================================================
This is the server for the encrypted chat system.
It accepts connections from multiple clients and forwards messages between them.

Features:
1. TCP socket server - Uses reliable TCP connections
2. Multi-threading - Handles multiple clients at once
3. Doubly Linked List - Stores connected clients
4. Message Queue - Queues messages before forwarding
5. Hash Table - Fast user lookup by username
6. Binary Search Tree - Stores message logs sorted by timestamp
7. Activity Logs - Sorted using merge sort
8. Encryption - All messages are encrypted using qmu1A

How to run:
    python server.py

Default port: 5000 (can be changed below)
================================================================================
"""

import socket           # For network communication
import threading        # For handling multiple clients
import time             # For timestamps
import json             # For message encoding

# Import our custom modules
from dsa_utils import (
    DoublyLinkedList,   # For storing connected clients
    Queue,              # For message queue
    HashTable,          # For user lookup
    BinarySearchTree,   # For message logs
    merge_sort,         # For sorting activity logs
    binary_search,      # For searching users
    Graph               # For user connections
)

from qmu1A import (
    SecureTunnel,       # For encrypted communication
    create_message,     # Helper to create messages
    parse_message,      # Helper to parse messages
    DEFAULT_SECRET_KEY  # The shared secret
)


# ==============================================================================
# SERVER CONFIGURATION
# ==============================================================================

# The port number to listen on
SERVER_PORT = 5000

# The IP address to bind to (0.0.0.0 means all interfaces)
SERVER_HOST = '0.0.0.0'

# Maximum number of pending connections
MAX_PENDING_CONNECTIONS = 10


# ==============================================================================
# CLIENT INFO CLASS
# ==============================================================================
# This class stores information about a connected client.

class ClientInfo:
    """
    Stores information about a single connected client.
    """
    
    def __init__(self, socket, address, username=None):
        """
        Create a new ClientInfo object.
        
        Parameters:
            socket: The client's socket connection
            address: The client's IP address and port
            username: The client's username (set after login)
        """
        self.socket = socket
        self.address = address
        self.username = username
        self.secure_tunnel = SecureTunnel(socket, DEFAULT_SECRET_KEY)
        self.connected_at = time.time()
    
    def __str__(self):
        """
        String representation for debugging.
        """
        return f"Client({self.username}@{self.address})"
    
    def __eq__(self, other):
        """
        Two clients are equal if they have the same username.
        """
        if isinstance(other, ClientInfo):
            return self.username == other.username
        return False


# ==============================================================================
# ACTIVITY LOG ENTRY CLASS
# ==============================================================================
# Used for storing and sorting activity logs.

class ActivityLogEntry:
    """
    A single entry in the activity log.
    """
    
    def __init__(self, timestamp, username, action, details=""):
        """
        Create a new log entry.
        
        Parameters:
            timestamp: When the action happened
            username: Who did the action
            action: What action was performed
            details: Extra details about the action
        """
        self.timestamp = timestamp
        self.username = username
        self.action = action
        self.details = details
    
    def __str__(self):
        """
        Format the log entry as a string.
        """
        time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.timestamp))
        return f"[{time_str}] {self.username}: {self.action} - {self.details}"
    
    def __lt__(self, other):
        """
        Compare by timestamp (for sorting).
        """
        return self.timestamp < other.timestamp
    
    def __gt__(self, other):
        """
        Compare by timestamp (for sorting).
        """
        return self.timestamp > other.timestamp
    
    def __eq__(self, other):
        """
        Compare by timestamp (for sorting).
        """
        return self.timestamp == other.timestamp


# ==============================================================================
# CHAT SERVER CLASS
# ==============================================================================
# The main server class that manages everything.

class ChatServer:
    """
    The main chat server that handles multiple clients.
    """
    
    def __init__(self, host=SERVER_HOST, port=SERVER_PORT):
        """
        Initialize the chat server.
        
        Parameters:
            host: The IP address to bind to
            port: The port number to listen on
        """
        self.host = host
        self.port = port
        
        # Create the main socket
        self.server_socket = None
        
        # Data structures for managing clients
        self.clients = DoublyLinkedList()      # Doubly linked list of connected clients
        self.user_lookup = HashTable()         # Hash table for O(1) username lookup
        self.message_queue = Queue()           # Queue for messages to broadcast
        self.message_logs = BinarySearchTree() # BST for message history
        self.user_graph = Graph()              # Graph of user connections
        
        # Activity logs (will be sorted with merge sort)
        self.activity_logs = []
        
        # Lock for thread-safe operations
        self.clients_lock = threading.Lock()
        
        # Flag to control server running state
        self.running = False
        
        # Start the message processor thread
        self.message_processor_thread = None
    
    def start(self):
        """
        Start the server and begin accepting connections.
        """
        try:
            # Step 1: Create the socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Allow reusing the address (helpful during development)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Step 2: Bind to the address
            self.server_socket.bind((self.host, self.port))
            
            # Step 3: Start listening
            self.server_socket.listen(MAX_PENDING_CONNECTIONS)
            
            self.running = True
            
            print("=" * 60)
            print("ENCRYPTED CHAT SERVER")
            print("=" * 60)
            print(f"Server started on {self.host}:{self.port}")
            print("Waiting for clients to connect...")
            print("=" * 60)
            
            # Log the server start
            self._log_activity("SERVER", "STARTED", f"Listening on port {self.port}")
            
            # Start the message processor thread
            self.message_processor_thread = threading.Thread(target=self._process_message_queue)
            self.message_processor_thread.daemon = True
            self.message_processor_thread.start()
            
            # Step 4: Accept connections in a loop
            while self.running:
                try:
                    # Accept a new connection
                    client_socket, client_address = self.server_socket.accept()
                    
                    print(f"\n[NEW CONNECTION] {client_address}")
                    
                    # Create a ClientInfo object
                    client_info = ClientInfo(client_socket, client_address)
                    
                    # Start a thread to handle this client
                    client_thread = threading.Thread(
                        target=self._handle_client,
                        args=(client_info,)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.error as e:
                    if self.running:
                        print(f"Socket error: {e}")
        
        except Exception as e:
            print(f"Error starting server: {e}")
        
        finally:
            self.stop()
    
    def stop(self):
        """
        Stop the server and disconnect all clients.
        """
        print("\n[SERVER] Shutting down...")
        
        self.running = False
        
        # Close all client connections
        with self.clients_lock:
            client_list = self.clients.to_list()
            for client in client_list:
                try:
                    client.socket.close()
                except:
                    pass
        
        # Close the server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        # Print final activity log
        self._print_sorted_activity_logs()
        
        print("[SERVER] Server stopped.")
    
    def _handle_client(self, client_info):
        """
        Handle a single client connection.
        This runs in a separate thread for each client.
        
        Parameters:
            client_info: The ClientInfo object for this client
        """
        try:
            # Step 1: Wait for login message
            login_successful = self._wait_for_login(client_info)
            
            if not login_successful:
                client_info.socket.close()
                return
            
            # Step 2: Add client to our data structures
            self._add_client(client_info)
            
            # Step 3: Send welcome message and user list
            self._send_welcome(client_info)
            
            # Step 4: Broadcast that a new user joined
            self._broadcast_user_joined(client_info)
            
            # Step 5: Main message loop
            while self.running:
                # Receive message from client
                message = client_info.secure_tunnel.receive()
                
                if message is None:
                    # Client disconnected
                    break
                
                # Parse the message
                msg_dict = parse_message(message)
                
                if msg_dict is None:
                    print(f"[ERROR] Invalid message from {client_info.username}")
                    continue
                
                # Handle the message based on type
                self._handle_message(client_info, msg_dict)
        
        except Exception as e:
            print(f"[ERROR] Client handler error: {e}")
        
        finally:
            # Clean up when client disconnects
            self._remove_client(client_info)
    
    def _wait_for_login(self, client_info):
        """
        Wait for a login message from the client.
        
        Parameters:
            client_info: The ClientInfo object
        
        Returns:
            True if login successful, False otherwise
        """
        try:
            # Receive the login message
            message = client_info.secure_tunnel.receive()
            
            if message is None:
                return False
            
            # Parse the message
            msg_dict = parse_message(message)
            
            if msg_dict is None or msg_dict.get('type') != 'login':
                print(f"[ERROR] Expected login message, got: {msg_dict}")
                return False
            
            # Get the username
            username = msg_dict.get('sender', '')
            
            if not username:
                print("[ERROR] Empty username")
                return False
            
            # Check if username is already taken
            if self.user_lookup.contains(username):
                # Send error message
                error_msg = create_message('error', 'SERVER', 'Username already taken')
                client_info.secure_tunnel.send(error_msg)
                return False
            
            # Set the username
            client_info.username = username
            
            print(f"[LOGIN] User '{username}' logged in from {client_info.address}")
            
            # Log the login
            self._log_activity(username, "LOGIN", f"Connected from {client_info.address}")
            
            return True
        
        except Exception as e:
            print(f"[ERROR] Login error: {e}")
            return False
    
    def _add_client(self, client_info):
        """
        Add a client to all our data structures.
        
        Parameters:
            client_info: The ClientInfo object
        """
        with self.clients_lock:
            # Add to doubly linked list
            self.clients.append(client_info)
            
            # Add to hash table for fast lookup
            self.user_lookup.put(client_info.username, client_info)
            
            # Add to user graph
            self.user_graph.add_vertex(client_info.username)
            
            # Connect to all existing users (everyone can chat with everyone)
            for existing_client in self.clients.to_list():
                if existing_client.username != client_info.username:
                    self.user_graph.add_edge(client_info.username, existing_client.username)
    
    def _remove_client(self, client_info):
        """
        Remove a client from all data structures.
        
        Parameters:
            client_info: The ClientInfo object
        """
        if client_info.username is None:
            return
        
        with self.clients_lock:
            # Remove from doubly linked list
            self.clients.delete(client_info)
            
            # Remove from hash table
            self.user_lookup.remove(client_info.username)
            
            # Remove from user graph
            self.user_graph.remove_vertex(client_info.username)
        
        # Close the socket
        try:
            client_info.socket.close()
        except:
            pass
        
        print(f"[LOGOUT] User '{client_info.username}' disconnected")
        
        # Log the logout
        self._log_activity(client_info.username, "LOGOUT", "Disconnected")
        
        # Broadcast that user left
        self._broadcast_user_left(client_info)
    
    def _send_welcome(self, client_info):
        """
        Send a welcome message and user list to a new client.
        
        Parameters:
            client_info: The ClientInfo object
        """
        # Send welcome message
        welcome_msg = create_message(
            'message',
            'SERVER',
            f"Welcome to the chat, {client_info.username}!"
        )
        client_info.secure_tunnel.send(welcome_msg)
        
        # Send current user list
        self._send_user_list(client_info)
    
    def _send_user_list(self, client_info):
        """
        Send the list of online users to a client.
        
        Parameters:
            client_info: The ClientInfo object
        """
        # Get all usernames
        usernames = self.user_lookup.get_all_keys()
        
        # Create the users message
        users_msg = create_message('users', 'SERVER', ','.join(usernames))
        
        client_info.secure_tunnel.send(users_msg)
    
    def _broadcast_user_joined(self, client_info):
        """
        Tell everyone that a new user joined.
        
        Parameters:
            client_info: The ClientInfo that just joined
        """
        # Create the join message
        join_msg = create_message(
            'join',
            'SERVER',
            client_info.username
        )
        
        # Queue the message for broadcast
        self.message_queue.enqueue(('broadcast', join_msg, None))
        
        # Also send updated user list to everyone
        self._broadcast_user_list()
    
    def _broadcast_user_left(self, client_info):
        """
        Tell everyone that a user left.
        
        Parameters:
            client_info: The ClientInfo that left
        """
        # Create the leave message
        leave_msg = create_message(
            'leave',
            'SERVER',
            client_info.username
        )
        
        # Queue the message for broadcast
        self.message_queue.enqueue(('broadcast', leave_msg, None))
        
        # Also send updated user list to everyone
        self._broadcast_user_list()
    
    def _broadcast_user_list(self):
        """
        Send the updated user list to all clients.
        """
        # Get all usernames
        usernames = self.user_lookup.get_all_keys()
        
        # Create the users message
        users_msg = create_message('users', 'SERVER', ','.join(usernames))
        
        # Queue the message for broadcast
        self.message_queue.enqueue(('broadcast', users_msg, None))
    
    def _handle_message(self, client_info, msg_dict):
        """
        Handle a message from a client.
        
        Parameters:
            client_info: The ClientInfo that sent the message
            msg_dict: The parsed message dictionary
        """
        msg_type = msg_dict.get('type', '')
        
        if msg_type == 'message':
            # Regular chat message - broadcast to all users
            self._handle_chat_message(client_info, msg_dict)
        
        elif msg_type == 'ping':
            # Ping message - respond with pong
            pong_msg = create_message('pong', 'SERVER', 'pong')
            client_info.secure_tunnel.send(pong_msg)
        
        elif msg_type == 'users':
            # User is requesting the user list
            self._send_user_list(client_info)
        
        elif msg_type == 'private':
            # Private message to a specific user
            self._handle_private_message(client_info, msg_dict)
        
        elif msg_type == 'file':
            # File transfer message
            self._handle_file_message(client_info, msg_dict)
            
        else:
            print(f"[WARNING] Unknown message type: {msg_type}")
    
    def _handle_file_message(self, client_info, msg_dict):
        """
        Handle a file transfer message.
        
        Parameters:
            client_info: The sender's ClientInfo
            msg_dict: The message dictionary
        """
        filename = msg_dict.get('filename', 'unknown')
        recipient = msg_dict.get('recipient', None)
        
        print(f"[FILE] {client_info.username} sent file: {filename}")
        self._log_activity(client_info.username, "FILE_SEND", filename)
        
        if recipient:
            # Send to specific user
            recipient_client = self.user_lookup.get(recipient)
            if recipient_client:
                recipient_client.secure_tunnel.send(msg_dict)
            else:
                error_msg = create_message('error', 'SERVER', f"User '{recipient}' not found")
                client_info.secure_tunnel.send(error_msg)
        else:
            # Broadcast to everyone (except sender)
            self.message_queue.enqueue(('broadcast', msg_dict, client_info.username))
    
    def _handle_chat_message(self, client_info, msg_dict):
        """
        Handle a chat message and broadcast it to all users.
        
        Parameters:
            client_info: The sender's ClientInfo
            msg_dict: The message dictionary
        """
        content = msg_dict.get('content', '')
        timestamp = msg_dict.get('timestamp', int(time.time()))
        
        print(f"[MESSAGE] {client_info.username}: {content}")
        
        # Log the message
        self._log_activity(client_info.username, "MESSAGE", content[:50])
        
        # Store in BST (using timestamp as key)
        log_entry = {
            'sender': client_info.username,
            'content': content,
            'timestamp': timestamp
        }
        self.message_logs.insert(timestamp, log_entry)
        
        # Create the broadcast message
        broadcast_msg = create_message(
            'message',
            client_info.username,
            content
        )
        
        # Queue for broadcast (exclude sender)
        self.message_queue.enqueue(('broadcast', broadcast_msg, client_info.username))
    
    def _handle_private_message(self, client_info, msg_dict):
        """
        Handle a private message to a specific user.
        
        Parameters:
            client_info: The sender's ClientInfo
            msg_dict: The message dictionary
        """
        content = msg_dict.get('content', '')
        recipient = msg_dict.get('recipient', '')
        
        if not recipient:
            return
        
        # Look up the recipient
        recipient_client = self.user_lookup.get(recipient)
        
        if recipient_client is None:
            # Recipient not found
            error_msg = create_message('error', 'SERVER', f"User '{recipient}' not found")
            client_info.secure_tunnel.send(error_msg)
            return
        
        # Create the private message
        private_msg = create_message(
            'private',
            client_info.username,
            content
        )
        
        # Send directly to recipient
        recipient_client.secure_tunnel.send(private_msg)
        
        print(f"[PRIVATE] {client_info.username} -> {recipient}: {content}")
    
    def _process_message_queue(self):
        """
        Process messages from the queue and send them.
        This runs in a separate thread.
        """
        while self.running:
            # Check if there are messages to send
            if not self.message_queue.is_empty():
                # Get the next message
                item = self.message_queue.dequeue()
                
                if item is not None:
                    action, message, exclude_user = item
                    
                    if action == 'broadcast':
                        self._do_broadcast(message, exclude_user)
            else:
                # Sleep a bit to avoid busy waiting
                time.sleep(0.01)
    
    def _do_broadcast(self, message, exclude_user=None):
        """
        Actually send a message to all connected clients.
        
        Parameters:
            message: The message dictionary to send
            exclude_user: Username to exclude (usually the sender)
        """
        with self.clients_lock:
            client_list = self.clients.to_list()
        
        for client in client_list:
            # Skip the excluded user
            if exclude_user and client.username == exclude_user:
                continue
            
            try:
                client.secure_tunnel.send(message)
            except Exception as e:
                print(f"[ERROR] Failed to send to {client.username}: {e}")
    
    def _log_activity(self, username, action, details=""):
        """
        Add an entry to the activity log.
        
        Parameters:
            username: Who performed the action
            action: What action was performed
            details: Extra details
        """
        entry = ActivityLogEntry(
            timestamp=time.time(),
            username=username,
            action=action,
            details=details
        )
        self.activity_logs.append(entry)
    
    def _print_sorted_activity_logs(self):
        """
        Print all activity logs, sorted by timestamp using merge sort.
        """
        if not self.activity_logs:
            print("\n[No activity logs]")
            return
        
        print("\n" + "=" * 60)
        print("ACTIVITY LOGS (Sorted by Timestamp using Merge Sort)")
        print("=" * 60)
        
        # Sort using merge sort
        # We need to convert to a list of timestamps for sorting
        timestamps = [entry.timestamp for entry in self.activity_logs]
        sorted_timestamps = merge_sort(timestamps)
        
        # Create a mapping from timestamp to entry
        timestamp_to_entry = {}
        for entry in self.activity_logs:
            if entry.timestamp not in timestamp_to_entry:
                timestamp_to_entry[entry.timestamp] = []
            timestamp_to_entry[entry.timestamp].append(entry)
        
        # Print in sorted order
        for ts in sorted_timestamps:
            entries = timestamp_to_entry.get(ts, [])
            for entry in entries:
                print(entry)
        
        print("=" * 60)
    
    def get_message_history(self):
        """
        Get all messages from the BST in chronological order.
        
        Returns:
            List of message dictionaries
        """
        return self.message_logs.get_all_data()
    
    def find_user(self, username):
        """
        Find a user using the hash table (O(1) lookup).
        
        Parameters:
            username: The username to find
        
        Returns:
            The ClientInfo if found, None otherwise
        """
        return self.user_lookup.get(username)
    
    def search_users(self, username):
        """
        Search for a user using binary search.
        Note: This requires a sorted list of usernames.
        
        Parameters:
            username: The username to search for
        
        Returns:
            The index if found, -1 otherwise
        """
        # Get all usernames and sort them
        usernames = self.user_lookup.get_all_keys()
        sorted_usernames = merge_sort(usernames)
        
        # Use binary search
        return binary_search(sorted_usernames, username)


# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def main():
    """
    Main function to start the server.
    """
    print("\n" + "=" * 60)
    print("STARTING ENCRYPTED CHAT SERVER")
    print("=" * 60)
    print(f"Port: {SERVER_PORT}")
    print(f"Encryption: qmu1A (XOR + Key Derivation + Salt + HMAC)")
    print("=" * 60)
    print("\nPress Ctrl+C to stop the server\n")
    
    # Create and start the server
    server = ChatServer()
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Shutting down...")
        server.stop()


if __name__ == "__main__":
    main()
