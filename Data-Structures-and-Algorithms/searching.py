from dataset import get_sample_clothing_items


# ==================================================
# LINEAR SEARCH
# ==================================================

def linear_search(clothes, item_id):

    comparisons = 0

    print("\n===== Linear Search =====")

    for item in clothes:

        comparisons += 1

        print("Checking Item ID:", item.item_id)

        if item.item_id == item_id:

            print("\nItem Found!")
            print("Comparisons:", comparisons)

            return item

    print("\nItem not found.")
    print("Comparisons:", comparisons)

    return None


# ==================================================
# BINARY SEARCH
# ==================================================

def binary_search(clothes, item_id):

    # Binary Search requires sorted data
    clothes = sorted(
        clothes,
        key=lambda item: item.item_id
    )

    low = 0
    high = len(clothes) - 1  # represent the current search range

    comparisons = 0

    print("\n===== Binary Search =====")

    while low <= high:

        mid = (low + high) // 2 # calculate the middle index

        comparisons += 1

        print(
            "Checking Item ID:",
            clothes[mid].item_id
        )

        if clothes[mid].item_id == item_id: 

            print("\nItem Found!")
            print("Comparisons:", comparisons)

            return clothes[mid]

        elif clothes[mid].item_id < item_id:

            low = mid + 1

        else:

            high = mid - 1

    print("\nItem not found.")
    print("Comparisons:", comparisons)

    return None


# ==================================================
# STYLERENT SEARCHING
# ==================================================

clothes = get_sample_clothing_items()

while True:

    print("\n========================================")
    print("       STYLERENT - SEARCHING")
    print("========================================")

    print("1. Linear Search")
    print("2. Binary Search")
    print("3. Back")

    choice = input("\nEnter your choice: ")


    # ------------------------------------------------
    # LINEAR SEARCH
    # ------------------------------------------------

    if choice == "1":

        item_id = int(
            input("\nEnter Item ID to search: ")
        )

        result = linear_search(
            clothes,
            item_id
        )

        if result is not None:

            print("\nItem Details:")
            print(result)


    # ------------------------------------------------
    # BINARY SEARCH
    # ------------------------------------------------

    elif choice == "2":

        item_id = int(
            input("\nEnter Item ID to search: ")
        )

        result = binary_search(
            clothes,
            item_id
        )

        if result is not None:

            print("\nItem Details:")
            print(result)


    # ------------------------------------------------
    # BACK
    # ------------------------------------------------

    elif choice == "3":

        print("\nReturning...")
        break


    else:

        print("\nInvalid choice.")