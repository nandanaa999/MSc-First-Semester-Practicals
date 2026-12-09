from linkedlist import LinkedList
from dataset import get_sample_clothing_items
from stack import Stack
from custom_queue import Queue
from infix_postfix import infix_to_postfix
from iterative_recursive import iterative_total, recursive_total


def clothing_management():
    clothes = get_sample_clothing_items()
    clothing_list = LinkedList()

    for item in clothes:
        clothing_list.insert(item)

    while True:
        print("\n--- Clothing Management ---")
        print("1. Display all clothing")
        print("2. Search clothing")
        print("3. Delete clothing")
        print("4. Back to main menu")

        choice = input("\nEnter your choice: ")

        match choice:
            case "1":
                print("\nClothing Items:")
                clothing_list.display()

            case "2":
                item_id = int(input("Enter Item ID to search: "))
                clothing_list.search(item_id)

            case "3":
                item_id = int(input("Enter Item ID to delete: "))
                clothing_list.delete(item_id)

            case "4":
                break

            case _:
                print("Invalid choice.")


def rental_history():
    rental_stack = Stack()

    while True:
        print("\n--- Rental History ---")
        print("1. Add rental/return operation")
        print("2. View rental history")
        print("3. View latest operation")
        print("4. Remove latest operation")
        print("5. Back to main menu")

        choice = input("\nEnter your choice: ")

        match choice:
            case "1":
                operation = input("Enter rental/return operation: ")
                rental_stack.push(operation)

            case "2":
                rental_stack.display()

            case "3":
                rental_stack.peek()

            case "4":
                rental_stack.pop()

            case "5":
                break

            case _:
                print("Invalid choice.")


def waiting_queue():
    customer_queue = Queue()

    while True:
        print("\n--- Waiting Queue ---")
        print("1. Add customer")
        print("2. View waiting queue")
        print("3. View next customer")
        print("4. Serve customer")
        print("5. Back to main menu")

        choice = input("\nEnter your choice: ")

        match choice:
            case "1":
                customer = input("Enter customer details: ")
                customer_queue.enqueue(customer)

            case "2":
                customer_queue.display()

            case "3":
                customer_queue.peek()

            case "4":
                customer_queue.dequeue()

            case "5":
                break

            case _:
                print("Invalid choice.")


def iterative_recursive():
    print("\n--- Iterative and Recursive Rental Calculation ---")

    price = int(input("Enter rental price per day: "))
    days = int(input("Enter number of rental days: "))

    iterative_result = iterative_total(price, days)
    recursive_result = recursive_total(price, days)

    print("\nUsing Iteration:", iterative_result)
    print("Using Recursion:", recursive_result)


def main_menu():
    while True:
        print("\n" + "=" * 40)
        print("           STYLERENT")
        print("      Rental Clothing Platform")
        print("=" * 40)

        print("1. Clothing Management")
        print("2. Rental History")
        print("3. Waiting Queue")
        print("4. Infix to Postfix")
        print("5. Iterative and Recursive")
        print("6. Exit")

        choice = input("\nEnter your choice: ")

        match choice:
            case "1":
                clothing_management()

            case "2":
                rental_history()

            case "3":
                waiting_queue()

            case "4":
                expression = input("Enter an infix expression: ")
                result = infix_to_postfix(expression)
                print("Postfix expression:", result)

            case "5":
                iterative_recursive()

            case "6":
                print("\nThank you for using StyleRent!")
                break

            case _:
                print("\nInvalid choice. Please try again.")


main_menu()
