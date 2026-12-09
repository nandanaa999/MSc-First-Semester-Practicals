from dataset import get_sample_clothing_items


# ==================================================
# INSERTION SORT
# ==================================================

def insertion_sort(clothes):

    for i in range(1, len(clothes)):

        current_item = clothes[i]
        j = i - 1

        while (
            j >= 0
            and clothes[j].daily_rate > current_item.daily_rate
        ):

            clothes[j + 1] = clothes[j]
            j -= 1

        clothes[j + 1] = current_item

    return clothes


# ==================================================
# MERGE SORT
# ==================================================

def merge_sort(clothes):

    if len(clothes) <= 1:
        return list(clothes)

    mid = len(clothes) // 2
    left = merge_sort(clothes[:mid])
    right = merge_sort(clothes[mid:])

    sorted_list = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if left[i].daily_rate <= right[j].daily_rate:
            sorted_list.append(left[i])
            i += 1
        else:
            sorted_list.append(right[j])
            j += 1

    sorted_list.extend(left[i:])
    sorted_list.extend(right[j:])

    return sorted_list


# ==================================================
# STYLERENT SORTING
# ==================================================

clothes = get_sample_clothing_items()

while True:

    print("\n========================================")
    print("        STYLERENT - SORTING")
    print("========================================")

    print("1. Sort by Daily Rental Rate (Insertion Sort)")
    print("2. Sort by Daily Rental Rate (Merge Sort)")
    print("3. Back")

    choice = input("\nEnter your choice: ")


    # ------------------------------------------------
    # INSERTION SORT
    # ------------------------------------------------

    if choice == "1":

        sorted_clothes = insertion_sort(list(clothes))

        print("\n===== Clothing Sorted by Daily Rental Rate (Insertion Sort) =====")

        for item in sorted_clothes:

            print(
                "Item ID:",
                item.item_id,
                "|",
                item.name,
                "| ₹",
                item.daily_rate,
                "/day"
            )


    # ------------------------------------------------
    # MERGE SORT
    # ------------------------------------------------

    elif choice == "2":

        print("\n--- Merge Sort (Divide and Conquer - O(N log N)) ---")
        print("1. Select 8 items from dataset by IDs (as per your wish)")
        print("2. Use default first 8 items from dataset (IDs 101-108)")
        print("3. Sort all 50 items from dataset")

        sub_choice = input("\nEnter choice (1/2/3, default 1): ").strip()
        clothes_map = {item.item_id: item for item in clothes}

        if sub_choice == "2":
            selected_subset = list(clothes[:8])
            print("\nLoaded first 8 items from dataset.")
        elif sub_choice == "3":
            selected_subset = list(clothes)
            print("\nLoaded all 50 items from dataset.")
        else:
            raw_ids = input("Enter 8 comma-separated Item IDs (101-150): ").strip()
            chosen_ids = [int(x.strip()) for x in raw_ids.replace(" ", ",").split(",") if x.strip().isdigit()]
            if len(chosen_ids) == 8 and all(iid in clothes_map for iid in chosen_ids):
                selected_subset = [clothes_map[iid] for iid in chosen_ids]
                print(f"\nLoaded your 8 selected items: {chosen_ids}")
            else:
                print("\nInvalid or non-8 IDs entered. Using default first 8 dataset items (IDs 101-108).")
                selected_subset = list(clothes[:8])

        sorted_clothes = merge_sort(list(selected_subset))

        print(f"\n===== {len(sorted_clothes)} Clothing Items Sorted by Daily Rental Rate (Merge Sort - O(N log N)) =====")

        for item in sorted_clothes:

            print(
                "Item ID:",
                item.item_id,
                "|",
                item.name,
                "| ₹",
                item.daily_rate,
                "/day"
            )


    # ------------------------------------------------
    # BACK
    # ------------------------------------------------

    elif choice == "3":

        print("\nReturning...")
        break


    else:

        print("\nInvalid choice.")