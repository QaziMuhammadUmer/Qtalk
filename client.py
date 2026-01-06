"""
================================================================================
CLIENT.PY - Encrypted Chat Client with Tkinter GUI
================================================================================
This is the client application for the encrypted chat system.
It connects to the server and allows users to send/receive messages.

Features:
1. Tkinter GUI - Simple graphical interface
2. Cross-platform - Works on Windows and Linux (Kali)
3. Encryption - All messages encrypted with qmu1A
4. Multi-threading - Separate thread for receiving messages
5. Message History - Stored in singly linked list
6. Online Users - Shows who's online
7. Stack - For undo functionality (optional)

How to run:
    python client.py

Requirements:
    - Python 3.x
    - tkinter (usually comes with Python)
================================================================================
"""

import socket           # For network communication
import threading        # For background receiving
import time             # For timestamps
import json             # For message encoding
import tkinter as tk    # For the GUI
from tkinter import messagebox, scrolledtext, simpledialog, filedialog, ttk
import os               # For file path operations

# Import our custom modules
from dsa_utils import (
    SinglyLinkedList,   # For message history
    Stack,              # For undo functionality
    Graph               # For user connections visualization
)

from qmu1A import (
    SecureTunnel,       # For encrypted communication
    create_message,     # Helper to create messages
    parse_message,      # Helper to parse messages
    DEFAULT_SECRET_KEY  # The shared secret
)

# Import file transfer module
from file_transfer import (
    FileTransferManager,    # For FTP/SFTP transfers
    P2PFileTransfer,        # For P2P file sharing via chat
    validate_file_size,     # To check file size limit
    format_file_size,       # To format size for display
    MAX_FILE_SIZE,          # 5MB limit
    SFTP_AVAILABLE          # Check if paramiko is installed
)


# ==============================================================================
# CLIENT CONFIGURATION
# ==============================================================================

# Default server address
DEFAULT_SERVER_HOST = '127.0.0.1'
DEFAULT_SERVER_PORT = 5000


# ==============================================================================
# CHAT CLIENT CLASS
# ==============================================================================
# This class handles all the networking for the client.

class ChatClient:
    """
    The chat client - handles connection to server.
    """
    
    def __init__(self, host=DEFAULT_SERVER_HOST, port=DEFAULT_SERVER_PORT):
        """
        Initialize the chat client.
        
        Parameters:
            host: The server IP address
            port: The server port number
        """
        self.host = host
        self.port = port
        self.socket = None
        self.secure_tunnel = None
        self.username = None
        self.connected = False
        
        # Data structures
        self.message_history = SinglyLinkedList()  # Store all messages
        self.undo_stack = Stack()                   # For undo functionality
        self.online_users = []                      # List of online users
        self.user_graph = Graph()                   # Graph of user connections
        
        # Callback functions for when messages/files are received
        self.on_message_callback = None
        self.on_users_callback = None
        self.on_file_callback = None  # Callback for file transfers
        
        # Thread for receiving messages
        self.receive_thread = None
    
    def connect(self, username):
        """
        Connect to the server and login.
        
        Parameters:
            username: The username to login with
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Step 1: Create socket and connect
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
            # Step 2: Create secure tunnel
            self.secure_tunnel = SecureTunnel(self.socket, DEFAULT_SECRET_KEY)
            
            # Step 3: Send login message
            login_msg = create_message('login', username, 'login')
            self.secure_tunnel.send(login_msg)
            
            # Step 4: Start receiving thread
            self.connected = True
            self.username = username
            
            self.receive_thread = threading.Thread(target=self._receive_loop)
            self.receive_thread.daemon = True
            self.receive_thread.start()
            
            print(f"[CLIENT] Connected to server as '{username}'")
            return True
        
        except Exception as e:
            print(f"[CLIENT] Connection failed: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """
        Disconnect from the server.
        """
        self.connected = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print("[CLIENT] Disconnected from server")
    
    def send_message(self, content):
        """
        Send a chat message to the server.
        
        Parameters:
            content: The message text to send
        
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.connected:
            return False
        
        try:
            # Create the message
            msg = create_message('message', self.username, content)
            
            # Send through secure tunnel
            self.secure_tunnel.send(msg)
            
            # Store in message history
            self.message_history.append({
                'sender': self.username,
                'content': content,
                'timestamp': time.time(),
                'outgoing': True
            })
            
            # Store in undo stack
            self.undo_stack.push({
                'type': 'message',
                'content': content,
                'timestamp': time.time()
            })
            
            return True
        
        except Exception as e:
            print(f"[CLIENT] Send error: {e}")
            return False
    
    def _receive_loop(self):
        """
        Background loop to receive messages from the server.
        """
        while self.connected:
            try:
                # Receive message
                message = self.secure_tunnel.receive()
                
                if message is None:
                    # Server disconnected
                    print("[CLIENT] Server disconnected")
                    self.connected = False
                    break
                
                # Parse the message
                msg_dict = parse_message(message)
                
                if msg_dict is None:
                    continue
                
                # Handle different message types
                self._handle_message(msg_dict)
            
            except Exception as e:
                if self.connected:
                    print(f"[CLIENT] Receive error: {e}")
                break
    
    def _handle_message(self, msg_dict):
        """
        Handle a received message.
        
        Parameters:
            msg_dict: The parsed message dictionary
        """
        msg_type = msg_dict.get('type', '')
        sender = msg_dict.get('sender', '')
        content = msg_dict.get('content', '')
        
        if msg_type == 'message':
            # Regular chat message
            self.message_history.append({
                'sender': sender,
                'content': content,
                'timestamp': time.time(),
                'outgoing': False
            })
            
            # Call the callback if set
            if self.on_message_callback:
                self.on_message_callback(sender, content)
        
        elif msg_type == 'users':
            # Update online users list
            if content:
                self.online_users = content.split(',')
            else:
                self.online_users = []
            
            # Update user graph
            self._update_user_graph()
            
            # Call the callback if set
            if self.on_users_callback:
                self.on_users_callback(self.online_users)
        
        elif msg_type == 'join':
            # User joined
            if self.on_message_callback:
                self.on_message_callback('SYSTEM', f"'{content}' joined the chat")
        
        elif msg_type == 'leave':
            # User left
            if self.on_message_callback:
                self.on_message_callback('SYSTEM', f"'{content}' left the chat")
        
        elif msg_type == 'private':
            # Private message
            if self.on_message_callback:
                self.on_message_callback(f"[PRIVATE] {sender}", content)
        
        elif msg_type == 'error':
            # Error from server
            if self.on_message_callback:
                self.on_message_callback('ERROR', content)
        
        elif msg_type == 'file':
            # File transfer received
            if self.on_file_callback:
                self.on_file_callback(msg_dict)
    
    def _update_user_graph(self):
        """
        Update the user connection graph.
        In this chat, everyone is connected to everyone.
        """
        self.user_graph = Graph()
        
        # Add all users as vertices
        for user in self.online_users:
            self.user_graph.add_vertex(user)
        
        # Connect everyone to everyone (complete graph)
        for i in range(len(self.online_users)):
            for j in range(i + 1, len(self.online_users)):
                self.user_graph.add_edge(
                    self.online_users[i],
                    self.online_users[j]
                )
    
    def get_message_history(self):
        """
        Get all messages in the history.
        
        Returns:
            List of message dictionaries
        """
        return self.message_history.to_list()
    
    def undo_last_action(self):
        """
        Undo the last action (pop from stack).
        
        Returns:
            The undone action, or None if stack is empty
        """
        return self.undo_stack.pop()


# ==============================================================================
# CHAT GUI CLASS
# ==============================================================================
# This class creates the graphical user interface.

class ChatGUI:
    """
    The graphical user interface for the chat client.
    Uses Tkinter for cross-platform compatibility.
    """
    
    def __init__(self):
        """
        Initialize the GUI.
        """
        # Create the main window
        self.root = tk.Tk()
        self.root.title("QTalk - Secure Encrypted Chat")
        self.root.geometry("850x650")
        self.root.minsize(700, 500)
        
        # Developer Info
        self.developer_name = "Qazi Muhammad Umer"
        self.developer_email = "qazi.m.66666@gmail.com"
        
        # Logo path
        self.logo_path = os.path.join(os.path.dirname(__file__), "qtalk_logo.png")
        self.logo_image = None  # Will be loaded when needed
        
        # Set colors for a clean white and blue theme
        self.bg_color = "#ffffff"           # White background
        self.fg_color = "#1a1a2e"           # Dark text
        self.accent_color = "#0ea5e9"       # Bright blue (QTalk blue)
        self.secondary_color = "#38bdf8"    # Light blue
        self.input_bg = "#f1f5f9"           # Light gray input
        self.message_bg = "#f8fafc"         # Very light gray for messages
        self.header_bg = "#0ea5e9"          # Blue header
        self.sidebar_bg = "#e0f2fe"         # Light blue sidebar
        
        # Configure the root window
        self.root.configure(bg=self.bg_color)
        
        # The chat client
        self.client = None
        
        # Build the GUI
        self._create_login_screen()
    
    def _create_login_screen(self):
        """
        Create the login screen with QTalk branding.
        """
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill="both", expand=True)
        
        # Main frame (centered)
        login_frame = tk.Frame(main_container, bg=self.bg_color)
        login_frame.place(relx=0.5, rely=0.45, anchor="center")
        
        # Try to load and display the logo
        try:
            from PIL import Image, ImageTk
            logo_img = Image.open(self.logo_path)
            # Resize logo to fit nicely
            logo_img = logo_img.resize((280, 100), Image.Resampling.LANCZOS)
            self.logo_image = ImageTk.PhotoImage(logo_img)
            
            logo_label = tk.Label(
                login_frame,
                image=self.logo_image,
                bg=self.bg_color
            )
            logo_label.pack(pady=(0, 20))
        except:
            # If PIL not available or logo not found, show text title
            title_label = tk.Label(
                login_frame,
                text="QTalk",
                font=("Arial", 36, "bold"),
                bg=self.bg_color,
                fg=self.accent_color
            )
            title_label.pack(pady=(0, 10))
        
        # Subtitle
        subtitle_label = tk.Label(
            login_frame,
            text="Secure Encrypted Messaging",
            font=("Arial", 12),
            bg=self.bg_color,
            fg="#64748b"
        )
        subtitle_label.pack(pady=(0, 30))
        
        # ===== Input Fields =====
        # Server host input
        host_frame = tk.Frame(login_frame, bg=self.bg_color)
        host_frame.pack(pady=8, fill="x")
        
        host_label = tk.Label(
            host_frame,
            text="Server IP:",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            width=12,
            anchor="e"
        )
        host_label.pack(side="left", padx=(0, 10))
        
        self.host_entry = tk.Entry(
            host_frame,
            font=("Arial", 12),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            width=25,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.accent_color,
            highlightbackground="#cbd5e1"
        )
        self.host_entry.insert(0, DEFAULT_SERVER_HOST)
        self.host_entry.pack(side="left", ipady=10, padx=5)
        
        # Server port input
        port_frame = tk.Frame(login_frame, bg=self.bg_color)
        port_frame.pack(pady=8, fill="x")
        
        port_label = tk.Label(
            port_frame,
            text="Port:",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            width=12,
            anchor="e"
        )
        port_label.pack(side="left", padx=(0, 10))
        
        self.port_entry = tk.Entry(
            port_frame,
            font=("Arial", 12),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            width=25,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.accent_color,
            highlightbackground="#cbd5e1"
        )
        self.port_entry.insert(0, str(DEFAULT_SERVER_PORT))
        self.port_entry.pack(side="left", ipady=10, padx=5)
        
        # Username input
        user_frame = tk.Frame(login_frame, bg=self.bg_color)
        user_frame.pack(pady=8, fill="x")
        
        user_label = tk.Label(
            user_frame,
            text="Username:",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            width=12,
            anchor="e"
        )
        user_label.pack(side="left", padx=(0, 10))
        
        self.username_entry = tk.Entry(
            user_frame,
            font=("Arial", 12),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            width=25,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.accent_color,
            highlightbackground="#cbd5e1"
        )
        self.username_entry.pack(side="left", ipady=10, padx=5)
        self.username_entry.focus()
        
        # Bind Enter key to connect
        self.username_entry.bind("<Return>", lambda e: self._connect())
        
        # Connect button
        connect_btn = tk.Button(
            login_frame,
            text="Connect",
            font=("Arial", 14, "bold"),
            bg=self.accent_color,
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self._connect,
            width=20,
            activebackground=self.secondary_color,
            activeforeground="white"
        )
        connect_btn.pack(pady=25, ipady=12)
        
        # Status label
        self.login_status = tk.Label(
            login_frame,
            text="",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#ef4444"
        )
        self.login_status.pack(pady=5)
        
        # ===== Footer with Developer Info =====
        footer_frame = tk.Frame(main_container, bg=self.bg_color)
        footer_frame.pack(side="bottom", fill="x", pady=20)
        
        # Developer info
        dev_label = tk.Label(
            footer_frame,
            text=f"Developed by: {self.developer_name}",
            font=("Arial", 10, "bold"),
            bg=self.bg_color,
            fg="#64748b"
        )
        dev_label.pack()
        
        email_label = tk.Label(
            footer_frame,
            text=f"Email: {self.developer_email}",
            font=("Arial", 9),
            bg=self.bg_color,
            fg="#94a3b8"
        )
        email_label.pack()
        
        # Encryption info
        encryption_label = tk.Label(
            footer_frame,
            text="Secured with QMU1A Encryption",
            font=("Arial", 9, "italic"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        encryption_label.pack(pady=(10, 0))
    
    def _connect(self):
        """
        Connect to the server.
        """
        # Get the input values
        host = self.host_entry.get().strip()
        port_str = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        
        # Validate inputs
        if not host:
            self.login_status.config(text="Please enter server IP")
            return
        
        if not port_str or not port_str.isdigit():
            self.login_status.config(text="Please enter valid port number")
            return
        
        if not username:
            self.login_status.config(text="Please enter a username")
            return
        
        if len(username) < 2:
            self.login_status.config(text="Username must be at least 2 characters")
            return
        
        port = int(port_str)
        
        # Update status
        self.login_status.config(text="Connecting...", fg="#ffcc00")
        self.root.update()
        
        # Create client and connect
        self.client = ChatClient(host, port)
        
        if self.client.connect(username):
            # Connection successful - show chat screen
            self._create_chat_screen()
        else:
            # Connection failed
            self.login_status.config(text="Connection failed! Check server address.", fg="#ff6b6b")
    
    def _create_chat_screen(self):
        """
        Create the main chat screen.
        """
        # Clear the login screen
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Update window title
        self.root.title(f"QTalk - {self.client.username}")
        
        # Set up callbacks
        self.client.on_message_callback = self._on_message_received
        self.client.on_users_callback = self._on_users_updated
        
        # ===== HEADER (Blue) =====
        header_frame = tk.Frame(self.root, bg=self.header_bg, height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        # Try to load small logo for header
        try:
            from PIL import Image, ImageTk
            small_logo = Image.open(self.logo_path)
            small_logo = small_logo.resize((100, 35), Image.Resampling.LANCZOS)
            self.header_logo = ImageTk.PhotoImage(small_logo)
            
            logo_header = tk.Label(
                header_frame,
                image=self.header_logo,
                bg=self.header_bg
            )
            logo_header.pack(side="left", padx=15, pady=10)
        except:
            pass
        
        header_label = tk.Label(
            header_frame,
            text=f"Welcome, {self.client.username}!",
            font=("Arial", 14, "bold"),
            bg=self.header_bg,
            fg="white"
        )
        header_label.pack(side="left", padx=10, pady=15)
        
        disconnect_btn = tk.Button(
            header_frame,
            text="Disconnect",
            font=("Arial", 10, "bold"),
            bg="#ef4444",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self._disconnect,
            activebackground="#dc2626"
        )
        disconnect_btn.pack(side="right", padx=15, pady=15, ipadx=10, ipady=3)
        
        # ===== MAIN CONTENT =====
        content_frame = tk.Frame(self.root, bg=self.bg_color)
        content_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # ===== USERS SIDEBAR (Light Blue) =====
        users_frame = tk.Frame(content_frame, bg=self.sidebar_bg, width=200)
        users_frame.pack(side="right", fill="y", padx=0)
        users_frame.pack_propagate(False)
        
        users_title = tk.Label(
            users_frame,
            text="Online Users",
            font=("Arial", 13, "bold"),
            bg=self.sidebar_bg,
            fg=self.fg_color
        )
        users_title.pack(pady=15)
        
        # Users listbox
        self.users_listbox = tk.Listbox(
            users_frame,
            font=("Arial", 11),
            bg="white",
            fg=self.fg_color,
            relief="flat",
            selectbackground=self.accent_color,
            selectforeground="white",
            activestyle="none",
            highlightthickness=1,
            highlightbackground="#bae6fd",
            highlightcolor=self.accent_color
        )
        self.users_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # ===== CHAT AREA =====
        chat_frame = tk.Frame(content_frame, bg=self.bg_color)
        chat_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        
        # Messages display
        self.messages_text = scrolledtext.ScrolledText(
            chat_frame,
            font=("Arial", 11),
            bg=self.message_bg,
            fg=self.fg_color,
            wrap="word",
            relief="solid",
            state="disabled",
            highlightthickness=1,
            highlightbackground="#e2e8f0",
            highlightcolor=self.accent_color
        )
        self.messages_text.pack(fill="both", expand=True)
        
        # Configure text tags for different message types (blue theme)
        self.messages_text.tag_config("system", foreground="#64748b", font=("Arial", 10, "italic"))
        self.messages_text.tag_config("own", foreground=self.accent_color, font=("Arial", 11, "bold"))
        self.messages_text.tag_config("other", foreground="#059669", font=("Arial", 11, "bold"))
        self.messages_text.tag_config("error", foreground="#dc2626", font=("Arial", 11, "bold"))
        self.messages_text.tag_config("private", foreground="#7c3aed", font=("Arial", 11, "bold"))
        
        # ===== INPUT AREA =====
        input_frame = tk.Frame(chat_frame, bg=self.bg_color)
        input_frame.pack(fill="x", pady=(15, 0))
        
        # Message input
        self.message_entry = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief="solid",
            highlightthickness=2,
            highlightcolor=self.accent_color,
            highlightbackground="#cbd5e1"
        )
        self.message_entry.pack(side="left", fill="x", expand=True, ipady=12)
        self.message_entry.focus()
        
        # Bind Enter key to send
        self.message_entry.bind("<Return>", lambda e: self._send_message())
        
        # File transfer button (packed first so it appears left of Send)
        file_btn = tk.Button(
            input_frame,
            text="File",
            font=("Arial", 12, "bold"),
            bg="#10b981",  # Green color
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self._show_file_transfer_dialog,
            width=8,
            activebackground="#059669"
        )
        file_btn.pack(side="right", padx=(10, 0), ipady=8)
        
        # Send button (packed last so it appears on far right)
        send_btn = tk.Button(
            input_frame,
            text="Send",
            font=("Arial", 12, "bold"),
            bg=self.accent_color,
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self._send_message,
            width=10,
            activebackground=self.secondary_color
        )
        send_btn.pack(side="right", padx=(10, 0), ipady=8)
        
        # Add file tag for file transfer messages
        self.messages_text.tag_config("file", foreground="#10b981", font=("Arial", 11, "bold"))
        
        # Set up file callback
        self.client.on_file_callback = self._on_file_received
        
        # Add welcome message
        self._add_message("SYSTEM", "Connected to server! Messages are encrypted with QMU1A.", "system")
        self._add_message("SYSTEM", f"File transfer enabled (max {format_file_size(MAX_FILE_SIZE)}). Click 'File' to send.", "system")
    
    def _show_file_transfer_dialog(self):
        """
        Show the file transfer dialog where user can select protocol and file.
        """
        # Create a new top-level window for the dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Send File")
        dialog.geometry("450x480")  # Increased height to ensure buttons are visible
        dialog.configure(bg=self.bg_color)
        dialog.resizable(True, True)  # Make resizable just in case
        dialog.transient(self.root)  # Make it modal-like
        dialog.grab_set()  # Grab focus
        
        # Center the dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 450) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 350) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Title
        title_label = tk.Label(
            dialog,
            text="Send File",
            font=("Arial", 16, "bold"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        title_label.pack(pady=(20, 10))
        
        # Size limit info
        info_label = tk.Label(
            dialog,
            text=f"Maximum file size: {format_file_size(MAX_FILE_SIZE)}",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#888888"
        )
        info_label.pack(pady=(0, 20))
        
        # Protocol selection frame
        protocol_frame = tk.Frame(dialog, bg=self.bg_color)
        protocol_frame.pack(pady=10, padx=30, fill="x")
        
        protocol_label = tk.Label(
            protocol_frame,
            text="Transfer Method:",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.fg_color
        )
        protocol_label.pack(side="left")
        
        # Protocol dropdown
        protocol_var = tk.StringVar(value="P2P (Chat)")
        
        # Build protocol options
        protocols = ["P2P (Chat)", "FTP"]
        if SFTP_AVAILABLE:
            protocols.append("SFTP")
        
        protocol_dropdown = ttk.Combobox(
            protocol_frame,
            textvariable=protocol_var,
            values=protocols,
            state="readonly",
            width=15
        )
        protocol_dropdown.pack(side="right")
        
        # File selection frame
        file_frame = tk.Frame(dialog, bg=self.bg_color)
        file_frame.pack(pady=10, padx=30, fill="x")
        
        file_label = tk.Label(
            file_frame,
            text="Selected File:",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.fg_color
        )
        file_label.pack(side="left")
        
        file_path_var = tk.StringVar(value="No file selected")
        file_path_label = tk.Label(
            file_frame,
            textvariable=file_path_var,
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#888888",
            wraplength=250,
            anchor="e"
        )
        file_path_label.pack(side="right")
        
        # Selected file variable (full path)
        selected_file = [None]  # Use list to allow modification in nested function
        
        # Browse button
        def browse_file():
            file_path = filedialog.askopenfilename(
                title="Select File to Send",
                filetypes=[
                    ("All Files", "*.*"),
                    ("Images", "*.png *.jpg *.jpeg *.gif *.bmp"),
                    ("Documents", "*.pdf *.doc *.docx *.txt"),
                    ("Archives", "*.zip *.rar *.7z")
                ]
            )
            if file_path:
                selected_file[0] = file_path
                # Validate file size
                is_valid, message = validate_file_size(file_path)
                if is_valid:
                    file_name = os.path.basename(file_path)
                    file_path_var.set(f"{file_name}\n{message}")
                else:
                    file_path_var.set(f"ERROR: {message}")
                    selected_file[0] = None
        
        browse_btn = tk.Button(
            dialog,
            text="Browse...",
            font=("Arial", 11),
            bg=self.input_bg,
            fg=self.fg_color,
            relief="flat",
            cursor="hand2",
            command=browse_file,
            width=15
        )
        browse_btn.pack(pady=15)
        
        # Server settings frame (for FTP/SFTP)
        server_frame = tk.Frame(dialog, bg=self.bg_color)
        server_frame.pack(pady=10, padx=30, fill="x")
        
        # FTP/SFTP server input (only shown for those protocols)
        server_label = tk.Label(
            server_frame,
            text="Server (for FTP/SFTP):",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#888888"
        )
        server_label.pack(side="left")
        
        server_entry = tk.Entry(
            server_frame,
            font=("Arial", 10),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief="flat",
            width=20
        )
        server_entry.insert(0, "ftp.example.com")
        server_entry.pack(side="right", ipady=5)
        
        # Status label
        status_var = tk.StringVar(value="")
        status_label = tk.Label(
            dialog,
            textvariable=status_var,
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#ffcc00"
        )
        status_label.pack(pady=10)
        
        # Send function
        def send_file():
            if selected_file[0] is None:
                status_var.set("Please select a file first!")
                return
            
            protocol = protocol_var.get()
            status_var.set(f"Sending via {protocol}...")
            dialog.update()
            
            if protocol == "P2P (Chat)":
                # Send through our encrypted chat tunnel
                try:
                    p2p = P2PFileTransfer(self.client.secure_tunnel)
                    success, message = p2p.send_file(selected_file[0])
                    
                    if success:
                        self._add_message("SYSTEM", f"File sent: {message}", "file")
                        dialog.destroy()
                    else:
                        status_var.set(f"Failed: {message}")
                except Exception as e:
                    status_var.set(f"Error: {str(e)}")
            
            elif protocol in ["FTP", "SFTP"]:
                # Use FTP/SFTP transfer
                server = server_entry.get().strip()
                if not server:
                    status_var.set("Please enter server address for FTP/SFTP")
                    return
                
                # For demo, show that it would connect
                # In real use, you'd need username/password
                self._add_message("SYSTEM", f"FTP/SFTP transfer requires server credentials. Server: {server}", "system")
                status_var.set("FTP/SFTP requires additional setup (see console)")
        
        # Button frame
        btn_frame = tk.Frame(dialog, bg=self.bg_color)
        btn_frame.pack(pady=20)
        
        send_file_btn = tk.Button(
            btn_frame,
            text="Send File",
            font=("Arial", 12, "bold"),
            bg="#10b981",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=send_file,
            width=12
        )
        send_file_btn.pack(side="left", padx=5, ipady=8)
        
        cancel_btn = tk.Button(
            btn_frame,
            text="Cancel",
            font=("Arial", 12),
            bg="#6b7280",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=dialog.destroy,
            width=12
        )
        cancel_btn.pack(side="left", padx=5, ipady=8)
    
    def _on_file_received(self, file_msg):
        """
        Handle a received file.
        
        Parameters:
            file_msg: The file message dictionary
        """
        sender = file_msg.get('sender', 'Unknown')
        filename = file_msg.get('filename', 'file')
        filesize = file_msg.get('filesize', 0)
        
        # Save the file
        save_dir = os.path.expanduser("~/Downloads")
        if not os.path.exists(save_dir):
            save_dir = "."
        
        success, message, file_path = P2PFileTransfer.receive_file(file_msg, save_dir)
        
        if success:
            self.root.after(0, lambda: self._add_message(
                f"FILE from {sender}",
                f"Received: {filename} ({format_file_size(filesize)}) - Saved to: {file_path}",
                "file"
            ))
        else:
            self.root.after(0, lambda: self._add_message(
                "ERROR",
                f"Failed to receive file: {message}",
                "error"
            ))
    
    def _send_message(self):
        """
        Send a message.
        """
        # Get the message text
        message = self.message_entry.get().strip()
        
        if not message:
            return
        
        # Clear the input
        self.message_entry.delete(0, tk.END)
        
        # Send the message
        if self.client.send_message(message):
            # Show our own message
            self._add_message(self.client.username, message, "own")
        else:
            self._add_message("ERROR", "Failed to send message", "error")
    
    def _on_message_received(self, sender, content):
        """
        Callback when a message is received.
        
        Parameters:
            sender: Who sent the message
            content: The message content
        """
        # Determine the tag to use
        if sender == "SYSTEM":
            tag = "system"
        elif sender == "ERROR":
            tag = "error"
        elif sender.startswith("[PRIVATE]"):
            tag = "private"
        else:
            tag = "other"
        
        # Add the message (use after to update from main thread)
        self.root.after(0, lambda: self._add_message(sender, content, tag))
    
    def _on_users_updated(self, users):
        """
        Callback when the user list is updated.
        
        Parameters:
            users: List of online usernames
        """
        # Update the listbox (use after to update from main thread)
        self.root.after(0, lambda: self._update_users_list(users))
    
    def _add_message(self, sender, content, tag="other"):
        """
        Add a message to the chat display.
        
        Parameters:
            sender: Who sent the message
            content: The message content
            tag: The style tag to use
        """
        # Enable editing
        self.messages_text.config(state="normal")
        
        # Get current time
        time_str = time.strftime("%H:%M")
        
        # Format the message
        if tag == "system":
            formatted = f"[{time_str}] ℹ️ {content}\n"
        elif tag == "own":
            formatted = f"[{time_str}] You: {content}\n"
        else:
            formatted = f"[{time_str}] {sender}: {content}\n"
        
        # Insert the message
        self.messages_text.insert(tk.END, formatted, tag)
        
        # Scroll to the bottom
        self.messages_text.see(tk.END)
        
        # Disable editing
        self.messages_text.config(state="disabled")
    
    def _update_users_list(self, users):
        """
        Update the online users listbox.
        
        Parameters:
            users: List of usernames
        """
        # Clear the listbox
        self.users_listbox.delete(0, tk.END)
        
        # Add each user
        for user in users:
            # Mark our own username
            if user == self.client.username:
                self.users_listbox.insert(tk.END, f"👤 {user} (you)")
            else:
                self.users_listbox.insert(tk.END, f"👤 {user}")
    
    def _disconnect(self):
        """
        Disconnect from the server and return to login screen.
        """
        if self.client:
            self.client.disconnect()
        
        # Show login screen again
        self._create_login_screen()
    
    def _on_closing(self):
        """
        Handle window close event.
        """
        if self.client and self.client.connected:
            self.client.disconnect()
        
        self.root.destroy()
    
    def run(self):
        """
        Start the GUI main loop.
        """
        # Set up window close handler
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # Start the main loop
        self.root.mainloop()


# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def main():
    """
    Main function to start the chat client.
    """
    print("\n" + "=" * 60)
    print("ENCRYPTED CHAT CLIENT")
    print("=" * 60)
    print("Encryption: QMU1A (XOR + Key Derivation + Salt + HMAC)")
    print("GUI: Tkinter")
    print("=" * 60)
    print("\nStarting GUI...")
    
    # Create and run the GUI
    gui = ChatGUI()
    gui.run()


if __name__ == "__main__":
    main()
