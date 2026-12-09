from dataset import get_sample_clothing_items


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def insert(self, data):
        new_node = Node(data)

        if self.head is None:
            self.head = new_node
        else:
            current = self.head

            while current.next is not None:
                current = current.next

            current.next = new_node

    def display(self):
        current = self.head

        while current is not None:
            print(current.data)
            current = current.next

    def search(self, item_id):
        current = self.head

        while current is not None:
            if current.data.item_id == item_id:
                print("Item found:")
                print(current.data)
                return
            current = current.next

        print("Item not found.")

    def delete(self, item_id):
        current = self.head
        previous = None

        while current is not None:
            if current.data.item_id == item_id:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next

                print("Item deleted.")
                return

            previous = current
            current = current.next

        print("Item not found.")


clothes = get_sample_clothing_items()

clothing_list = LinkedList()

for item in clothes:
    clothing_list.insert(item)

print("\nClothing items in Linked List:")
clothing_list.display()

print("\nSearching for Item ID 110:")
clothing_list.search(110)

print("\nDeleting Item ID 110:")
clothing_list.delete(110)

print("\nLinked List after deletion:")
clothing_list.display()


  