**QTalk – Secure Encrypted Chat System
Project Overview**

QTalk is a secure encrypted chat application developed in Python using a client–server architecture. It provides real-time messaging and file transfer within a local network (LAN) while demonstrating core concepts of cryptography, networking, data structures, and algorithms.

All communication is protected using a custom encryption algorithm (QMU1A), ensuring confidentiality and message integrity. The system includes a graphical user interface built with Tkinter and supports multiple concurrent users.

This project is designed primarily for educational and academic purposes.

:)

**Key Features**

Secure end-to-end encrypted messaging

Custom QMU1A encryption with hashing and integrity checks

Multi-client support using a centralized server

Tkinter-based graphical user interface

File transfer support (P2P, FTP, SFTP – limited size)

Implementation of multiple data structures and sorting algorithms

Cross-platform clients (Windows and Linux)

:)

**Technology Stack**

Language: Python 3.8+

GUI: Tkinter

Networking: Socket Programming

Security: Custom XOR-based encryption, SHA-256 HMAC

Optional: Paramiko for SFTP

:)

**Installation and Setup
Prerequisites**

Python 3.8 or higher

Git

**Clone Repository**
git clone https://github.com/QaziMuhammadUmer/Qtalk.git
cd qtalk

**Install Dependencies
**pip install -r requirements.txt


**Optional (for SFTP support):
**
pip install paramiko

**Running the Application
**Step 1: Start the Server (Kali Linux Only)
python3 server.py


Expected output:

ENCRYPTED CHAT SERVER
Server started on 0.0.0.0:5000
Waiting for clients to connect...


**Note: The server is optimized and tested on Kali Linux.
**
**Step 2: Start Client (Windows or Kali)
**python3 client.py

**Step 3: Connect
**
Enter server IP address

Port: 5000

**Choose a username
**
Click Connect

:)

**Network Requirements
**
All devices must be on the same Local Area Network (LAN)

Internet-based communication is not supported

**To find server IP on Kali:
**
ip addr
or
ifconfig

Project Structure
qtalk/
├── client.py          # Client GUI application
├── server.py          # Chat server (Kali Linux)
├── qmu1A.py           # Encryption algorithm
├── dsa_utils.py       # Data structures and algorithms
├── file_transfer.py   # File transfer module
├── requirements.txt   # Dependencies
├── qtalk_logo.png     # Application logo
└── README.md

**Security Design
**
Custom QMU1A encryption

Per-message random salt

SHA-256 HMAC for integrity verification

Encrypted communication channel

Important: This encryption is not industry-audited and is intended for learning purposes only.

**Implemented Data Structures
**
Singly and doubly linked lists

Circular linked list

Stack and queue

Binary search tree

Graph

Hash table

Sorting algorithms include merge sort, quick sort, heap sort, bubble sort, selection sort, and insertion sort.

:)

**Limitations
**
Works only on a single LAN

No internet or public IP support

Maximum file size: 5 MB

No message persistence after server restart

Not suitable for real-world secure communication

**Developer
**
Qazi Muhammad Umer
Email: qazi.m.66666@gmail.com

License

Educational use only. Not intended for production deployment.

:)
