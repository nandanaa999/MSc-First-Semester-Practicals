class Stack:
    def __init__(self):
        self.items = []

    def push(self, operation):
        self.items.append(operation)
        print("Operation added to stack.")

    def pop(self):
        if len(self.items) == 0:
            print("Stack is empty.")
            return None

        operation = self.items.pop()
        print("Removed operation:", operation)
        return operation

    def peek(self):
        if len(self.items) == 0:
            print("Stack is empty.")
            return None

        print("Top operation:", self.items[-1])
        return self.items[-1]

    def display(self):
        if len(self.items) == 0:
            print("Stack is empty.")
            return

        print("\nRental/Return History:")
        for operation in reversed(self.items):
            print(operation)


# Create a stack
rental_stack = Stack()

# Add rental operations
rental_stack.push("Rented Item 103 - Three Piece Navy Suit")
rental_stack.push("Returned Item 110 - Designer Evening Saree")
rental_stack.push("Rented Item 125 - Pathani Suit Set")

# Display stack
rental_stack.display()

# View the most recent operation
rental_stack.peek()

# Remove the most recent operation
rental_stack.pop()

# Display stack after removal
rental_stack.display()
