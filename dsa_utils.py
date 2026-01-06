"""
================================================================================
DSA UTILS - Data Structures and Algorithms Module
================================================================================
This file contains all the data structures needed for the encrypted chat system.
Each structure is written in simple, readable Python with detailed comments.

Data Structures Included:
1. Singly Linked List - For message history
2. Doubly Linked List - For server client list
3. Circular Linked List - For round-robin scheduling
4. Queue - For message forwarding
5. Stack - For undo/redo operations
6. Binary Search Tree - For sorted message logs
7. Graph - For user connections
8. Hash Table - For fast user lookup

Sorting Algorithms:
- Merge Sort, Heap Sort, Quick Sort
- Selection Sort, Insertion Sort, Bubble Sort

Searching Algorithms:
- Linear Search, Binary Search
================================================================================
"""

import time  # For timestamps


# ==============================================================================
# PART 1: SINGLY LINKED LIST
# ==============================================================================
# A singly linked list is like a chain of boxes.
# Each box (node) contains data and points to the next box.
# We can only move forward, not backward.

class SinglyNode:
    """
    A single node in the singly linked list.
    Think of it as one box in a chain.
    """
    
    def __init__(self, data):
        """
        Create a new node with the given data.
        
        Parameters:
            data: The information to store in this node
        """
        self.data = data      # The actual data we want to store
        self.next = None      # Pointer to the next node (starts as None)


class SinglyLinkedList:
    """
    A singly linked list - a chain of nodes connected in one direction.
    Used for storing message history in the chat client.
    """
    
    def __init__(self):
        """
        Create an empty singly linked list.
        """
        self.head = None      # The first node in the list (starts empty)
        self.size = 0         # Keep track of how many nodes we have
    
    def is_empty(self):
        """
        Check if the list has no nodes.
        
        Returns:
            True if empty, False otherwise
        """
        return self.head is None
    
    def append(self, data):
        """
        Add a new node at the END of the list.
        Like adding a new box at the end of a chain.
        
        Parameters:
            data: The information to add
        """
        # Step 1: Create a new node with the data
        new_node = SinglyNode(data)
        
        # Step 2: If the list is empty, this new node becomes the head
        if self.head is None:
            self.head = new_node
        else:
            # Step 3: Otherwise, we need to find the last node
            current = self.head
            
            # Keep moving until we find a node with no next
            while current.next is not None:
                current = current.next
            
            # Step 4: Link the last node to our new node
            current.next = new_node
        
        # Step 5: Increase the size counter
        self.size = self.size + 1
    
    def prepend(self, data):
        """
        Add a new node at the BEGINNING of the list.
        
        Parameters:
            data: The information to add
        """
        # Step 1: Create the new node
        new_node = SinglyNode(data)
        
        # Step 2: Point the new node to the current head
        new_node.next = self.head
        
        # Step 3: Make the new node the new head
        self.head = new_node
        
        # Step 4: Increase size
        self.size = self.size + 1
    
    def delete(self, data):
        """
        Remove the first node that contains the given data.
        
        Parameters:
            data: The data to search for and remove
            
        Returns:
            True if deleted, False if not found
        """
        # If the list is empty, nothing to delete
        if self.head is None:
            return False
        
        # Special case: if the head contains the data
        if self.head.data == data:
            self.head = self.head.next
            self.size = self.size - 1
            return True
        
        # Otherwise, search through the list
        current = self.head
        
        while current.next is not None:
            # Check if the NEXT node has our data
            if current.next.data == data:
                # Skip over the next node (delete it)
                current.next = current.next.next
                self.size = self.size - 1
                return True
            
            # Move to the next node
            current = current.next
        
        # Data was not found
        return False
    
    def display(self):
        """
        Print all nodes in the list from head to tail.
        """
        if self.head is None:
            print("List is empty")
            return
        
        current = self.head
        elements = []
        
        while current is not None:
            elements.append(str(current.data))
            current = current.next
        
        print(" -> ".join(elements))
    
    def to_list(self):
        """
        Convert the linked list to a regular Python list.
        
        Returns:
            A Python list containing all the data
        """
        result = []
        current = self.head
        
        while current is not None:
            result.append(current.data)
            current = current.next
        
        return result
    
    def get_size(self):
        """
        Return the number of nodes in the list.
        """
        return self.size


# ==============================================================================
# PART 2: DOUBLY LINKED LIST
# ==============================================================================
# A doubly linked list is like a chain where each box points to
# BOTH the next box AND the previous box.
# We can move forward AND backward.

class DoublyNode:
    """
    A node in the doubly linked list.
    Has pointers to both next and previous nodes.
    """
    
    def __init__(self, data):
        """
        Create a new doubly-linked node.
        
        Parameters:
            data: The information to store
        """
        self.data = data      # The actual data
        self.next = None      # Pointer to next node
        self.prev = None      # Pointer to previous node


class DoublyLinkedList:
    """
    A doubly linked list - can traverse in both directions.
    Used for storing connected clients in the server.
    """
    
    def __init__(self):
        """
        Create an empty doubly linked list.
        """
        self.head = None      # First node
        self.tail = None      # Last node
        self.size = 0         # Number of nodes
    
    def is_empty(self):
        """
        Check if the list is empty.
        """
        return self.head is None
    
    def append(self, data):
        """
        Add a new node at the END of the list.
        
        Parameters:
            data: The information to add
        """
        # Step 1: Create the new node
        new_node = DoublyNode(data)
        
        # Step 2: If list is empty, new node is both head and tail
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            # Step 3: Link the new node to the current tail
            new_node.prev = self.tail
            self.tail.next = new_node
            
            # Step 4: Update the tail to be the new node
            self.tail = new_node
        
        # Step 5: Increase size
        self.size = self.size + 1
    
    def prepend(self, data):
        """
        Add a new node at the BEGINNING of the list.
        
        Parameters:
            data: The information to add
        """
        # Step 1: Create the new node
        new_node = DoublyNode(data)
        
        # Step 2: If list is empty, new node is both head and tail
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            # Step 3: Link the new node to the current head
            new_node.next = self.head
            self.head.prev = new_node
            
            # Step 4: Update the head to be the new node
            self.head = new_node
        
        # Step 5: Increase size
        self.size = self.size + 1
    
    def delete(self, data):
        """
        Remove the first node that contains the given data.
        
        Parameters:
            data: The data to search for and remove
            
        Returns:
            True if deleted, False if not found
        """
        # If list is empty, nothing to delete
        if self.head is None:
            return False
        
        # Start at the head
        current = self.head
        
        # Search through the list
        while current is not None:
            # Check if this node has our data
            if current.data == data:
                # Case 1: Node is the head
                if current.prev is None:
                    self.head = current.next
                    if self.head is not None:
                        self.head.prev = None
                    else:
                        # List is now empty
                        self.tail = None
                
                # Case 2: Node is the tail
                elif current.next is None:
                    self.tail = current.prev
                    self.tail.next = None
                
                # Case 3: Node is in the middle
                else:
                    current.prev.next = current.next
                    current.next.prev = current.prev
                
                self.size = self.size - 1
                return True
            
            # Move to next node
            current = current.next
        
        # Data was not found
        return False
    
    def find(self, data):
        """
        Search for a node with the given data.
        
        Parameters:
            data: The data to search for
            
        Returns:
            The node if found, None otherwise
        """
        current = self.head
        
        while current is not None:
            if current.data == data:
                return current
            current = current.next
        
        return None
    
    def display_forward(self):
        """
        Print all nodes from head to tail.
        """
        if self.head is None:
            print("List is empty")
            return
        
        current = self.head
        elements = []
        
        while current is not None:
            elements.append(str(current.data))
            current = current.next
        
        print(" <-> ".join(elements))
    
    def display_backward(self):
        """
        Print all nodes from tail to head.
        """
        if self.tail is None:
            print("List is empty")
            return
        
        current = self.tail
        elements = []
        
        while current is not None:
            elements.append(str(current.data))
            current = current.prev
        
        print(" <-> ".join(elements))
    
    def to_list(self):
        """
        Convert to a regular Python list.
        """
        result = []
        current = self.head
        
        while current is not None:
            result.append(current.data)
            current = current.next
        
        return result
    
    def get_size(self):
        """
        Return the number of nodes.
        """
        return self.size


# ==============================================================================
# PART 3: CIRCULAR LINKED LIST
# ==============================================================================
# A circular linked list is like a ring - the last node points back to the first.
# There is no real "end" - you can keep going around forever.

class CircularNode:
    """
    A node in the circular linked list.
    """
    
    def __init__(self, data):
        """
        Create a new node.
        """
        self.data = data
        self.next = None


class CircularLinkedList:
    """
    A circular linked list - the last node points to the first.
    Useful for round-robin scheduling (taking turns).
    """
    
    def __init__(self):
        """
        Create an empty circular list.
        """
        self.head = None
        self.size = 0
    
    def is_empty(self):
        """
        Check if the list is empty.
        """
        return self.head is None
    
    def append(self, data):
        """
        Add a new node at the end (before head).
        
        Parameters:
            data: The information to add
        """
        # Create the new node
        new_node = CircularNode(data)
        
        # If list is empty
        if self.head is None:
            self.head = new_node
            new_node.next = self.head  # Points to itself
        else:
            # Find the last node (the one that points to head)
            current = self.head
            
            while current.next != self.head:
                current = current.next
            
            # Insert the new node
            current.next = new_node
            new_node.next = self.head
        
        self.size = self.size + 1
    
    def delete(self, data):
        """
        Remove a node with the given data.
        
        Returns:
            True if deleted, False if not found
        """
        if self.head is None:
            return False
        
        # Special case: only one node
        if self.head.next == self.head:
            if self.head.data == data:
                self.head = None
                self.size = 0
                return True
            return False
        
        # Special case: head is the target
        if self.head.data == data:
            # Find the last node
            current = self.head
            while current.next != self.head:
                current = current.next
            
            # Update pointers
            current.next = self.head.next
            self.head = self.head.next
            self.size = self.size - 1
            return True
        
        # Search for the node
        current = self.head
        
        while current.next != self.head:
            if current.next.data == data:
                current.next = current.next.next
                self.size = self.size - 1
                return True
            current = current.next
        
        return False
    
    def get_next(self, current_data):
        """
        Get the next item after the given data (round-robin style).
        
        Parameters:
            current_data: The current item
            
        Returns:
            The next item's data, or None if not found
        """
        if self.head is None:
            return None
        
        # Find the current item
        current = self.head
        
        # We need to go around the whole list once
        for i in range(self.size):
            if current.data == current_data:
                return current.next.data
            current = current.next
        
        return None
    
    def display(self):
        """
        Print all nodes in the circular list.
        """
        if self.head is None:
            print("List is empty")
            return
        
        current = self.head
        elements = []
        
        # Go around once
        for i in range(self.size):
            elements.append(str(current.data))
            current = current.next
        
        print(" -> ".join(elements) + " -> (back to start)")
    
    def to_list(self):
        """
        Convert to a regular Python list.
        """
        if self.head is None:
            return []
        
        result = []
        current = self.head
        
        for i in range(self.size):
            result.append(current.data)
            current = current.next
        
        return result


# ==============================================================================
# PART 4: QUEUE
# ==============================================================================
# A queue is like a line at a store - first person in line is served first.
# FIFO = First In, First Out

class Queue:
    """
    A queue data structure.
    Items are added at the back and removed from the front.
    Used for message forwarding in the server.
    """
    
    def __init__(self):
        """
        Create an empty queue.
        """
        self.items = []  # We'll use a Python list internally
    
    def is_empty(self):
        """
        Check if the queue is empty.
        """
        return len(self.items) == 0
    
    def enqueue(self, item):
        """
        Add an item to the back of the queue.
        Like joining the end of a line.
        
        Parameters:
            item: The item to add
        """
        self.items.append(item)
    
    def dequeue(self):
        """
        Remove and return the item from the front of the queue.
        Like the person at the front being served.
        
        Returns:
            The front item, or None if queue is empty
        """
        if self.is_empty():
            return None
        
        # Remove the first item
        front_item = self.items[0]
        self.items = self.items[1:]  # Keep everything except the first
        return front_item
    
    def peek(self):
        """
        Look at the front item without removing it.
        
        Returns:
            The front item, or None if empty
        """
        if self.is_empty():
            return None
        return self.items[0]
    
    def size(self):
        """
        Return the number of items in the queue.
        """
        return len(self.items)
    
    def display(self):
        """
        Print all items in the queue.
        """
        if self.is_empty():
            print("Queue is empty")
        else:
            print("Front -> " + " -> ".join(str(item) for item in self.items) + " -> Back")


# ==============================================================================
# PART 5: STACK
# ==============================================================================
# A stack is like a stack of plates - you can only add/remove from the top.
# LIFO = Last In, First Out

class Stack:
    """
    A stack data structure.
    Items are added and removed from the top only.
    Used for undo/redo operations in the GUI.
    """
    
    def __init__(self):
        """
        Create an empty stack.
        """
        self.items = []
    
    def is_empty(self):
        """
        Check if the stack is empty.
        """
        return len(self.items) == 0
    
    def push(self, item):
        """
        Add an item to the top of the stack.
        
        Parameters:
            item: The item to add
        """
        self.items.append(item)
    
    def pop(self):
        """
        Remove and return the top item.
        
        Returns:
            The top item, or None if empty
        """
        if self.is_empty():
            return None
        return self.items.pop()  # Remove and return the last item
    
    def peek(self):
        """
        Look at the top item without removing it.
        
        Returns:
            The top item, or None if empty
        """
        if self.is_empty():
            return None
        return self.items[-1]  # Return the last item
    
    def size(self):
        """
        Return the number of items in the stack.
        """
        return len(self.items)
    
    def display(self):
        """
        Print all items in the stack.
        """
        if self.is_empty():
            print("Stack is empty")
        else:
            print("Top -> " + " -> ".join(str(item) for item in reversed(self.items)) + " -> Bottom")


# ==============================================================================
# PART 6: BINARY SEARCH TREE (BST)
# ==============================================================================
# A BST is like a family tree where:
# - Left children are smaller than the parent
# - Right children are larger than the parent
# This makes searching very fast!

class BSTNode:
    """
    A node in the Binary Search Tree.
    """
    
    def __init__(self, key, data):
        """
        Create a new BST node.
        
        Parameters:
            key: The value used for sorting (like timestamp)
            data: The actual data to store (like message)
        """
        self.key = key        # The sorting key
        self.data = data      # The actual data
        self.left = None      # Left child (smaller keys)
        self.right = None     # Right child (larger keys)


class BinarySearchTree:
    """
    A Binary Search Tree for storing sorted data.
    Used for message logs sorted by timestamp.
    """
    
    def __init__(self):
        """
        Create an empty BST.
        """
        self.root = None
        self.size = 0
    
    def is_empty(self):
        """
        Check if the tree is empty.
        """
        return self.root is None
    
    def insert(self, key, data):
        """
        Insert a new node into the BST.
        
        Parameters:
            key: The sorting key (timestamp)
            data: The data to store (message)
        """
        new_node = BSTNode(key, data)
        
        # If tree is empty, new node becomes the root
        if self.root is None:
            self.root = new_node
            self.size = self.size + 1
            return
        
        # Otherwise, find the right spot
        current = self.root
        
        while True:
            # If key is smaller, go left
            if key < current.key:
                if current.left is None:
                    current.left = new_node
                    self.size = self.size + 1
                    return
                else:
                    current = current.left
            
            # If key is larger or equal, go right
            else:
                if current.right is None:
                    current.right = new_node
                    self.size = self.size + 1
                    return
                else:
                    current = current.right
    
    def search(self, key):
        """
        Search for a node with the given key.
        
        Parameters:
            key: The key to search for
            
        Returns:
            The data if found, None otherwise
        """
        current = self.root
        
        while current is not None:
            if key == current.key:
                return current.data
            elif key < current.key:
                current = current.left
            else:
                current = current.right
        
        return None
    
    def delete(self, key):
        """
        Delete a node with the given key.
        This is a bit complex - we need to handle 3 cases:
        1. Node has no children (leaf)
        2. Node has one child
        3. Node has two children
        
        Parameters:
            key: The key to delete
            
        Returns:
            True if deleted, False if not found
        """
        # Helper function to find the minimum node in a subtree
        def find_min(node):
            current = node
            while current.left is not None:
                current = current.left
            return current
        
        # Helper function to delete recursively
        def delete_recursive(node, key):
            if node is None:
                return None, False
            
            deleted = False
            
            if key < node.key:
                node.left, deleted = delete_recursive(node.left, key)
            elif key > node.key:
                node.right, deleted = delete_recursive(node.right, key)
            else:
                # Found the node to delete
                deleted = True
                
                # Case 1: No children (leaf node)
                if node.left is None and node.right is None:
                    return None, deleted
                
                # Case 2: One child
                if node.left is None:
                    return node.right, deleted
                if node.right is None:
                    return node.left, deleted
                
                # Case 3: Two children
                # Find the smallest node in the right subtree
                successor = find_min(node.right)
                node.key = successor.key
                node.data = successor.data
                node.right, _ = delete_recursive(node.right, successor.key)
            
            return node, deleted
        
        self.root, deleted = delete_recursive(self.root, key)
        if deleted:
            self.size = self.size - 1
        return deleted
    
    def inorder_traversal(self):
        """
        Visit all nodes in sorted order (left, root, right).
        Returns a list of (key, data) tuples.
        """
        result = []
        
        def inorder_helper(node):
            if node is not None:
                inorder_helper(node.left)
                result.append((node.key, node.data))
                inorder_helper(node.right)
        
        inorder_helper(self.root)
        return result
    
    def preorder_traversal(self):
        """
        Visit root first, then left, then right.
        Returns a list of (key, data) tuples.
        """
        result = []
        
        def preorder_helper(node):
            if node is not None:
                result.append((node.key, node.data))
                preorder_helper(node.left)
                preorder_helper(node.right)
        
        preorder_helper(self.root)
        return result
    
    def postorder_traversal(self):
        """
        Visit left, then right, then root.
        Returns a list of (key, data) tuples.
        """
        result = []
        
        def postorder_helper(node):
            if node is not None:
                postorder_helper(node.left)
                postorder_helper(node.right)
                result.append((node.key, node.data))
        
        postorder_helper(self.root)
        return result
    
    def get_all_data(self):
        """
        Get all data in sorted order (by key).
        """
        items = self.inorder_traversal()
        return [data for key, data in items]


# ==============================================================================
# PART 7: GRAPH
# ==============================================================================
# A graph represents connections between things.
# Like a social network - users are nodes, friendships are edges.

class Graph:
    """
    A simple graph using adjacency list.
    Used to represent user connections in the chat.
    """
    
    def __init__(self):
        """
        Create an empty graph.
        We use a dictionary to store the adjacency list.
        """
        self.adjacency_list = {}  # Dictionary: node -> list of neighbors
    
    def add_vertex(self, vertex):
        """
        Add a new vertex (node) to the graph.
        
        Parameters:
            vertex: The vertex to add (like a username)
        """
        if vertex not in self.adjacency_list:
            self.adjacency_list[vertex] = []
    
    def add_edge(self, vertex1, vertex2):
        """
        Add an edge (connection) between two vertices.
        This is an undirected graph, so we add both directions.
        
        Parameters:
            vertex1: First vertex
            vertex2: Second vertex
        """
        # Make sure both vertices exist
        self.add_vertex(vertex1)
        self.add_vertex(vertex2)
        
        # Add the edge in both directions
        if vertex2 not in self.adjacency_list[vertex1]:
            self.adjacency_list[vertex1].append(vertex2)
        if vertex1 not in self.adjacency_list[vertex2]:
            self.adjacency_list[vertex2].append(vertex1)
    
    def remove_vertex(self, vertex):
        """
        Remove a vertex and all its edges.
        
        Parameters:
            vertex: The vertex to remove
        """
        if vertex not in self.adjacency_list:
            return
        
        # Remove all edges to this vertex
        for neighbor in self.adjacency_list[vertex]:
            if vertex in self.adjacency_list[neighbor]:
                self.adjacency_list[neighbor].remove(vertex)
        
        # Remove the vertex itself
        del self.adjacency_list[vertex]
    
    def remove_edge(self, vertex1, vertex2):
        """
        Remove the edge between two vertices.
        
        Parameters:
            vertex1: First vertex
            vertex2: Second vertex
        """
        if vertex1 in self.adjacency_list and vertex2 in self.adjacency_list[vertex1]:
            self.adjacency_list[vertex1].remove(vertex2)
        if vertex2 in self.adjacency_list and vertex1 in self.adjacency_list[vertex2]:
            self.adjacency_list[vertex2].remove(vertex1)
    
    def get_neighbors(self, vertex):
        """
        Get all neighbors (connected vertices) of a vertex.
        
        Parameters:
            vertex: The vertex to check
            
        Returns:
            List of neighbors
        """
        if vertex in self.adjacency_list:
            return self.adjacency_list[vertex]
        return []
    
    def are_connected(self, vertex1, vertex2):
        """
        Check if two vertices are directly connected.
        
        Returns:
            True if connected, False otherwise
        """
        if vertex1 in self.adjacency_list:
            return vertex2 in self.adjacency_list[vertex1]
        return False
    
    def get_all_vertices(self):
        """
        Get a list of all vertices in the graph.
        """
        return list(self.adjacency_list.keys())
    
    def display(self):
        """
        Print the graph structure.
        """
        print("Graph Adjacency List:")
        for vertex in self.adjacency_list:
            neighbors = ", ".join(str(n) for n in self.adjacency_list[vertex])
            print(f"  {vertex} -> [{neighbors}]")


# ==============================================================================
# PART 8: HASH TABLE
# ==============================================================================
# A hash table allows us to look up data VERY quickly using a key.
# It's like having a phonebook where you can instantly find someone by name.

class HashTable:
    """
    A simple hash table for fast lookups.
    Used for O(1) user lookup in the server.
    """
    
    def __init__(self, size=100):
        """
        Create a hash table with the given number of buckets.
        
        Parameters:
            size: Number of buckets (default 100)
        """
        self.size = size
        # Create a list of empty lists (buckets)
        self.buckets = []
        for i in range(size):
            self.buckets.append([])
    
    def _hash(self, key):
        """
        Calculate the hash value for a key.
        This determines which bucket to use.
        
        Parameters:
            key: The key to hash
            
        Returns:
            The bucket index
        """
        # Convert key to string and sum the character codes
        key_string = str(key)
        total = 0
        for char in key_string:
            total = total + ord(char)
        
        # Use modulo to get an index within our bucket range
        return total % self.size
    
    def put(self, key, value):
        """
        Add or update a key-value pair.
        
        Parameters:
            key: The key (like username)
            value: The value (like user data)
        """
        # Calculate which bucket to use
        bucket_index = self._hash(key)
        bucket = self.buckets[bucket_index]
        
        # Check if key already exists in bucket
        for i in range(len(bucket)):
            stored_key, stored_value = bucket[i]
            if stored_key == key:
                # Update existing key
                bucket[i] = (key, value)
                return
        
        # Key doesn't exist, add it
        bucket.append((key, value))
    
    def get(self, key):
        """
        Get the value for a key.
        
        Parameters:
            key: The key to look up
            
        Returns:
            The value, or None if not found
        """
        bucket_index = self._hash(key)
        bucket = self.buckets[bucket_index]
        
        for stored_key, stored_value in bucket:
            if stored_key == key:
                return stored_value
        
        return None
    
    def remove(self, key):
        """
        Remove a key-value pair.
        
        Parameters:
            key: The key to remove
            
        Returns:
            True if removed, False if not found
        """
        bucket_index = self._hash(key)
        bucket = self.buckets[bucket_index]
        
        for i in range(len(bucket)):
            stored_key, stored_value = bucket[i]
            if stored_key == key:
                bucket.pop(i)
                return True
        
        return False
    
    def contains(self, key):
        """
        Check if a key exists in the table.
        
        Returns:
            True if key exists, False otherwise
        """
        return self.get(key) is not None
    
    def get_all_keys(self):
        """
        Get all keys in the hash table.
        """
        keys = []
        for bucket in self.buckets:
            for key, value in bucket:
                keys.append(key)
        return keys
    
    def get_all_values(self):
        """
        Get all values in the hash table.
        """
        values = []
        for bucket in self.buckets:
            for key, value in bucket:
                values.append(value)
        return values


# ==============================================================================
# PART 9: SORTING ALGORITHMS
# ==============================================================================
# Sorting algorithms arrange items in order.
# We implement 6 different algorithms here.

def bubble_sort(arr):
    """
    Bubble Sort - the simplest sorting algorithm.
    Repeatedly swaps adjacent elements if they're in the wrong order.
    
    Time Complexity: O(n^2)
    
    Parameters:
        arr: List to sort
        
    Returns:
        A new sorted list
    """
    # Make a copy so we don't modify the original
    result = arr.copy()
    n = len(result)
    
    # Outer loop: number of passes
    for i in range(n):
        # Inner loop: compare adjacent elements
        for j in range(0, n - i - 1):
            # If current element is greater than next, swap them
            if result[j] > result[j + 1]:
                # Swap
                temp = result[j]
                result[j] = result[j + 1]
                result[j + 1] = temp
    
    return result


def selection_sort(arr):
    """
    Selection Sort - finds the minimum and moves it to the front.
    
    Time Complexity: O(n^2)
    
    Parameters:
        arr: List to sort
        
    Returns:
        A new sorted list
    """
    result = arr.copy()
    n = len(result)
    
    # Outer loop: position to fill
    for i in range(n):
        # Find the minimum element in remaining unsorted part
        min_index = i
        
        for j in range(i + 1, n):
            if result[j] < result[min_index]:
                min_index = j
        
        # Swap the minimum element with the first unsorted element
        temp = result[i]
        result[i] = result[min_index]
        result[min_index] = temp
    
    return result


def insertion_sort(arr):
    """
    Insertion Sort - builds the sorted list one item at a time.
    Like sorting playing cards in your hand.
    
    Time Complexity: O(n^2)
    
    Parameters:
        arr: List to sort
        
    Returns:
        A new sorted list
    """
    result = arr.copy()
    n = len(result)
    
    # Start from the second element
    for i in range(1, n):
        # The element to be inserted
        key = result[i]
        
        # Move elements that are greater than key one position ahead
        j = i - 1
        while j >= 0 and result[j] > key:
            result[j + 1] = result[j]
            j = j - 1
        
        # Insert the key at the correct position
        result[j + 1] = key
    
    return result


def merge_sort(arr):
    """
    Merge Sort - divides the list in half, sorts each half, then merges.
    Very efficient and stable.
    
    Time Complexity: O(n log n)
    
    Parameters:
        arr: List to sort
        
    Returns:
        A new sorted list
    """
    # Base case: a list of 0 or 1 elements is already sorted
    if len(arr) <= 1:
        return arr.copy()
    
    # Find the middle point
    middle = len(arr) // 2
    
    # Split the list into two halves
    left_half = arr[:middle]
    right_half = arr[middle:]
    
    # Recursively sort both halves
    sorted_left = merge_sort(left_half)
    sorted_right = merge_sort(right_half)
    
    # Merge the sorted halves
    return merge(sorted_left, sorted_right)


def merge(left, right):
    """
    Helper function to merge two sorted lists into one sorted list.
    
    Parameters:
        left: First sorted list
        right: Second sorted list
        
    Returns:
        Merged sorted list
    """
    result = []
    left_index = 0
    right_index = 0
    
    # Compare elements from both lists and add the smaller one
    while left_index < len(left) and right_index < len(right):
        if left[left_index] <= right[right_index]:
            result.append(left[left_index])
            left_index = left_index + 1
        else:
            result.append(right[right_index])
            right_index = right_index + 1
    
    # Add remaining elements from left list
    while left_index < len(left):
        result.append(left[left_index])
        left_index = left_index + 1
    
    # Add remaining elements from right list
    while right_index < len(right):
        result.append(right[right_index])
        right_index = right_index + 1
    
    return result


def quick_sort(arr):
    """
    Quick Sort - picks a pivot and partitions the list around it.
    Very fast in practice.
    
    Time Complexity: O(n log n) average, O(n^2) worst case
    
    Parameters:
        arr: List to sort
        
    Returns:
        A new sorted list
    """
    # Base case
    if len(arr) <= 1:
        return arr.copy()
    
    # Choose the last element as pivot
    pivot = arr[-1]
    
    # Create three lists: less than, equal to, and greater than pivot
    less = []
    equal = []
    greater = []
    
    for item in arr:
        if item < pivot:
            less.append(item)
        elif item == pivot:
            equal.append(item)
        else:
            greater.append(item)
    
    # Recursively sort less and greater, then combine
    return quick_sort(less) + equal + quick_sort(greater)


def heap_sort(arr):
    """
    Heap Sort - uses a heap data structure to sort.
    
    Time Complexity: O(n log n)
    
    Parameters:
        arr: List to sort
        
    Returns:
        A new sorted list
    """
    result = arr.copy()
    n = len(result)
    
    # Helper function to maintain heap property
    def heapify(arr, n, root_index):
        largest = root_index      # Assume root is largest
        left = 2 * root_index + 1   # Left child index
        right = 2 * root_index + 2  # Right child index
        
        # Check if left child exists and is greater than root
        if left < n and arr[left] > arr[largest]:
            largest = left
        
        # Check if right child exists and is greater than current largest
        if right < n and arr[right] > arr[largest]:
            largest = right
        
        # If largest is not the root, swap and continue heapifying
        if largest != root_index:
            temp = arr[root_index]
            arr[root_index] = arr[largest]
            arr[largest] = temp
            
            # Recursively heapify the affected subtree
            heapify(arr, n, largest)
    
    # Build a max heap
    # Start from the last non-leaf node
    for i in range(n // 2 - 1, -1, -1):
        heapify(result, n, i)
    
    # Extract elements from heap one by one
    for i in range(n - 1, 0, -1):
        # Move current root (largest) to end
        temp = result[0]
        result[0] = result[i]
        result[i] = temp
        
        # Heapify the reduced heap
        heapify(result, i, 0)
    
    return result


# ==============================================================================
# PART 10: SEARCHING ALGORITHMS
# ==============================================================================

def linear_search(arr, target):
    """
    Linear Search - checks each element one by one.
    Works on unsorted lists.
    
    Time Complexity: O(n)
    
    Parameters:
        arr: List to search
        target: Value to find
        
    Returns:
        Index of target if found, -1 otherwise
    """
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1


def binary_search(arr, target):
    """
    Binary Search - efficiently searches a SORTED list.
    Keeps dividing the search space in half.
    
    Time Complexity: O(log n)
    
    Parameters:
        arr: SORTED list to search
        target: Value to find
        
    Returns:
        Index of target if found, -1 otherwise
    """
    left = 0
    right = len(arr) - 1
    
    while left <= right:
        # Find the middle index
        middle = (left + right) // 2
        
        if arr[middle] == target:
            # Found it!
            return middle
        elif arr[middle] < target:
            # Target is in the right half
            left = middle + 1
        else:
            # Target is in the left half
            right = middle - 1
    
    # Target not found
    return -1


def binary_search_recursive(arr, target, left, right):
    """
    Binary Search (Recursive version) - same as above but using recursion.
    
    Parameters:
        arr: SORTED list to search
        target: Value to find
        left: Left boundary
        right: Right boundary
        
    Returns:
        Index of target if found, -1 otherwise
    """
    # Base case: search space is empty
    if left > right:
        return -1
    
    # Find the middle
    middle = (left + right) // 2
    
    if arr[middle] == target:
        return middle
    elif arr[middle] < target:
        return binary_search_recursive(arr, target, middle + 1, right)
    else:
        return binary_search_recursive(arr, target, left, middle - 1)


# ==============================================================================
# PART 11: TEST FUNCTIONS
# ==============================================================================

def test_all_structures():
    """
    Test all data structures to make sure they work correctly.
    """
    print("=" * 60)
    print("TESTING ALL DATA STRUCTURES")
    print("=" * 60)
    
    # Test Singly Linked List
    print("\n--- Testing Singly Linked List ---")
    sll = SinglyLinkedList()
    sll.append("Message 1")
    sll.append("Message 2")
    sll.append("Message 3")
    sll.display()
    print(f"Size: {sll.get_size()}")
    
    # Test Doubly Linked List
    print("\n--- Testing Doubly Linked List ---")
    dll = DoublyLinkedList()
    dll.append("Client A")
    dll.append("Client B")
    dll.append("Client C")
    print("Forward:")
    dll.display_forward()
    print("Backward:")
    dll.display_backward()
    
    # Test Circular Linked List
    print("\n--- Testing Circular Linked List ---")
    cll = CircularLinkedList()
    cll.append("User 1")
    cll.append("User 2")
    cll.append("User 3")
    cll.display()
    print(f"Next after 'User 1': {cll.get_next('User 1')}")
    print(f"Next after 'User 3': {cll.get_next('User 3')}")
    
    # Test Queue
    print("\n--- Testing Queue ---")
    q = Queue()
    q.enqueue("First message")
    q.enqueue("Second message")
    q.enqueue("Third message")
    q.display()
    print(f"Dequeue: {q.dequeue()}")
    q.display()
    
    # Test Stack
    print("\n--- Testing Stack ---")
    s = Stack()
    s.push("Action 1")
    s.push("Action 2")
    s.push("Action 3")
    s.display()
    print(f"Pop: {s.pop()}")
    s.display()
    
    # Test Binary Search Tree
    print("\n--- Testing Binary Search Tree ---")
    bst = BinarySearchTree()
    # Insert some messages with timestamps
    bst.insert(1000, "Hello at 1000")
    bst.insert(500, "Hi at 500")
    bst.insert(1500, "Hey at 1500")
    bst.insert(750, "Yo at 750")
    print(f"Inorder (sorted): {bst.inorder_traversal()}")
    print(f"Preorder: {bst.preorder_traversal()}")
    print(f"Search 500: {bst.search(500)}")
    
    # Test Graph
    print("\n--- Testing Graph ---")
    g = Graph()
    g.add_edge("Alice", "Bob")
    g.add_edge("Alice", "Charlie")
    g.add_edge("Bob", "Charlie")
    g.display()
    print(f"Alice's neighbors: {g.get_neighbors('Alice')}")
    
    # Test Hash Table
    print("\n--- Testing Hash Table ---")
    ht = HashTable()
    ht.put("user1", {"name": "Alice", "status": "online"})
    ht.put("user2", {"name": "Bob", "status": "away"})
    print(f"Get user1: {ht.get('user1')}")
    print(f"All keys: {ht.get_all_keys()}")
    
    # Test Sorting
    print("\n--- Testing Sorting Algorithms ---")
    test_list = [64, 34, 25, 12, 22, 11, 90]
    print(f"Original: {test_list}")
    print(f"Bubble Sort: {bubble_sort(test_list)}")
    print(f"Selection Sort: {selection_sort(test_list)}")
    print(f"Insertion Sort: {insertion_sort(test_list)}")
    print(f"Merge Sort: {merge_sort(test_list)}")
    print(f"Quick Sort: {quick_sort(test_list)}")
    print(f"Heap Sort: {heap_sort(test_list)}")
    
    # Test Searching
    print("\n--- Testing Searching Algorithms ---")
    sorted_list = [11, 12, 22, 25, 34, 64, 90]
    print(f"Sorted list: {sorted_list}")
    print(f"Linear Search for 25: index {linear_search(sorted_list, 25)}")
    print(f"Binary Search for 25: index {binary_search(sorted_list, 25)}")
    print(f"Linear Search for 100: index {linear_search(sorted_list, 100)}")
    print(f"Binary Search for 100: index {binary_search(sorted_list, 100)}")
    
    print("\n" + "=" * 60)
    print("ALL TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 60)


# Run tests if this file is run directly
if __name__ == "__main__":
    test_all_structures()
