import heapq
from dataset import get_sample_clothing_items


# ==================================================
# CREATE PRIORITY QUEUE
# ==================================================

def create_priority_queue(clothes):

    priority_queue = []

    for item in clothes:

        heapq.heappush(
            priority_queue,
            (
                item.daily_rate,
                item.item_id,
                item.name
            )
        )

    return priority_queue


# ==================================================
# STYLERENT - PRIORITY PROCESSING
# ==================================================

clothes = get_sample_clothing_items()

priority_queue = create_priority_queue(clothes)


while True:

    print("\n========================================")
    print("      STYLERENT - PRIORITY PROCESSING")
    print("========================================")

    print("1. View Priority Queue")
    print("2. Process Next Item")
    print("3. Back")

    choice = input("\nEnter your choice: ")


    # ------------------------------------------------
    # VIEW PRIORITY QUEUE
    # ------------------------------------------------

    if choice == "1":

        if not priority_queue:

            print("\nPriority queue is empty.")

        else:

            print("\n===== Priority Queue =====")
            print("Lowest rental rate has highest priority.\n")

            for item in sorted(priority_queue):

                print(
                    "Item ID:",
                    item[1],
                    "|",
                    item[2],
                    "| ₹",
                    item[0],
                    "/day"
                )


    # ------------------------------------------------
    # PROCESS NEXT ITEM
    # ------------------------------------------------

    elif choice == "2":

        if not priority_queue:

            print("\nPriority queue is empty.")

        else:

            item = heapq.heappop(priority_queue)

            print("\n===== Processing Next Item =====")

            print(
                "Item ID:",
                item[1]
            )

            print(
                "Clothing:",
                item[2]
            )

            print(
                "Daily Rate: ₹",
                item[0]
            )

            print(
                "\nItem has been removed from the priority queue."
            )

            print(
                "Remaining items in queue:",
                len(priority_queue)
            )


    # ------------------------------------------------
    # BACK
    # ------------------------------------------------

    elif choice == "3":

        print("\nReturning...")
        break


    else:

        print("\nInvalid choice.")