class Queue:
    def __init__(self):
        self.customers = []

    def enqueue(self, customer):
        self.customers.append(customer)
        print("Customer added to waiting queue.")

    def dequeue(self):
        if len(self.customers) == 0:
            print("Queue is empty.")
            return None

        customer = self.customers.pop(0)
        print("Customer served:", customer)
        return customer

    def peek(self):
        if len(self.customers) == 0:
            print("Queue is empty.")
            return None

        print("Next customer:", self.customers[0])
        return self.customers[0]

    def display(self):
        if len(self.customers) == 0:
            print("Queue is empty.")
            return

        print("\nCustomer Waiting Queue:")
        for customer in self.customers:
            print(customer)


# Create a queue
waiting_queue = Queue()

# Add customers waiting for an unavailable clothing item
waiting_queue.enqueue("Customer 1 - Waiting for Item 103")
waiting_queue.enqueue("Customer 2 - Waiting for Item 110")
waiting_queue.enqueue("Customer 3 - Waiting for Item 125")

# Display the queue
waiting_queue.display()

# View the next customer
waiting_queue.peek()

# Serve the first customer
waiting_queue.dequeue()

# Display the queue after serving
waiting_queue.display()
