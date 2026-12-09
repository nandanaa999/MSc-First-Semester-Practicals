import tkinter as tk
from dataset import get_sample_clothing_items


# ==================================================
# BST NODE
# ==================================================

class BSTNode:

    def __init__(self, item):
        self.item = item
        self.left = None
        self.right = None


# ==================================================
# BINARY SEARCH TREE
# ==================================================

class BinarySearchTree:

    def __init__(self):
        self.root = None

    # Insert using Item ID
    def insert(self, item):

        new_node = BSTNode(item)

        if self.root is None:
            self.root = new_node
            return

        current = self.root

        while True:

            # Smaller ID goes to the left
            if item.item_id < current.item.item_id:

                if current.left is None:
                    current.left = new_node
                    return

                current = current.left

            # Larger ID goes to the right
            elif item.item_id > current.item.item_id:

                if current.right is None:
                    current.right = new_node
                    return

                current = current.right

            # Duplicate ID
            else:
                return

    # Search for an Item ID
    def search(self, item_id):

        current = self.root

        while current is not None:

            if item_id == current.item.item_id:
                return current.item

            elif item_id < current.item.item_id:
                current = current.left

            else:
                current = current.right

        return None

    # Inorder traversal
    def inorder(self, node, result):

        if node is not None:

            self.inorder(
                node.left,
                result
            )

            result.append(
                node.item.item_id
            )

            self.inorder(
                node.right,
                result
            )


# ==================================================
# FIND ITEM FROM DATASET
# ==================================================

def find_item(item_id):

    clothes = get_sample_clothing_items()

    for item in clothes:

        if item.item_id == item_id:
            return item

    return None


# ==================================================
# FIND HEIGHT OF BST
# ==================================================

def get_height(node):

    if node is None:
        return 0

    left_height = get_height(node.left)
    right_height = get_height(node.right)

    return 1 + max(
        left_height,
        right_height
    )


# ==================================================
# FIND POSITIONS OF BST NODES
# ==================================================

def get_positions(
    node,
    positions,
    left,
    right,
    depth
):

    if node is None:
        return

    # Put current node in the middle
    # of its available horizontal space

    x = (left + right) // 2

    y = 70 + depth * 100

    positions[id(node)] = (
        x,
        y
    )

    # Left subtree gets left half
    get_positions(
        node.left,
        positions,
        left,
        x,
        depth + 1
    )

    # Right subtree gets right half
    get_positions(
        node.right,
        positions,
        x,
        right,
        depth + 1
    )


# ==================================================
# DRAW BST
# ==================================================

def draw_tree(
    canvas,
    node,
    positions
):

    if node is None:
        return

    x, y = positions[id(node)]

    radius = 35

    # ----------------------------------------------
    # LEFT CHILD
    # ----------------------------------------------

    if node.left is not None:

        child_x, child_y = positions[
            id(node.left)
        ]

        canvas.create_line(
            x,
            y + radius,
            child_x,
            child_y - radius,
            width=2
        )

    # ----------------------------------------------
    # RIGHT CHILD
    # ----------------------------------------------

    if node.right is not None:

        child_x, child_y = positions[
            id(node.right)
        ]

        canvas.create_line(
            x,
            y + radius,
            child_x,
            child_y - radius,
            width=2
        )

    # ----------------------------------------------
    # DRAW CIRCLE
    # ----------------------------------------------

    canvas.create_oval(
        x - radius,
        y - radius,
        x + radius,
        y + radius,
        fill="white",
        outline="black",
        width=2
    )

    # ----------------------------------------------
    # DISPLAY ITEM ID
    # ----------------------------------------------

    canvas.create_text(
        x,
        y,
        text=str(node.item.item_id),
        font=("Arial", 11, "bold")
    )

    # Draw left subtree
    draw_tree(
        canvas,
        node.left,
        positions
    )

    # Draw right subtree
    draw_tree(
        canvas,
        node.right,
        positions
    )


# ==================================================
# DISPLAY BST GRAPHICALLY
# ==================================================

def show_tree(tree, search_id):

    height = get_height(
        tree.root
    )

    # Minimum width based on tree height
    canvas_width = max(
        1000,
        (2 ** height) * 70
    )

    canvas_width = min(
        canvas_width,
        1600
    )

    canvas_height = max(
        500,
        height * 110 + 50
    )

    window = tk.Tk()

    window.title(
        "StyleRent - Binary Search Tree"
    )

    window.geometry(
        "1200x750"
    )

    # ----------------------------------------------
    # TITLE
    # ----------------------------------------------

    tk.Label(
        window,
        text="StyleRent - Binary Search Tree",
        font=("Arial", 18, "bold")
    ).pack(pady=10)

    # ----------------------------------------------
    # CANVAS
    # ----------------------------------------------

    canvas = tk.Canvas(
        window,
        width=1150,
        height=500,
        bg="white"
    )

    canvas.pack()

    # ----------------------------------------------
    # FIND NODE POSITIONS
    # ----------------------------------------------

    positions = {}

    get_positions(
        tree.root,
        positions,
        50,
        canvas_width - 50,
        0
    )

    # Center the drawing
    shift = (
        575 - canvas_width // 2
    )

    centered_positions = {}

    for node_id, position in positions.items():

        x, y = position

        centered_positions[node_id] = (
            x + shift,
            y
        )

    # ----------------------------------------------
    # DRAW BST
    # ----------------------------------------------

    draw_tree(
        canvas,
        tree.root,
        centered_positions
    )

    # ----------------------------------------------
    # INORDER TRAVERSAL
    # ----------------------------------------------

    inorder = []

    tree.inorder(
        tree.root,
        inorder
    )

    tk.Label(
        window,
        text=(
            "Inorder: "
            + " -> ".join(
                map(str, inorder)
            )
        ),
        font=("Arial", 11)
    ).pack(pady=8)

    # ----------------------------------------------
    # SEARCH RESULT
    # ----------------------------------------------

    result = tree.search(
        search_id
    )

    if result is not None:

        search_text = (
            "Search for "
            + str(search_id)
            + ": Found"
        )

    else:

        search_text = (
            "Search for "
            + str(search_id)
            + ": Not Found"
        )

    tk.Label(
        window,
        text=search_text,
        font=("Arial", 11, "bold")
    ).pack(pady=5)

    window.mainloop()


# ==================================================
# CREATE BINARY SEARCH TREE
# ==================================================

tree = BinarySearchTree()

print("\n======================================")
print("       STYLERENT BINARY SEARCH TREE")
print("======================================")

print("\nEnter StyleRent Item IDs.")
print("Enter 0 when you are finished.\n")


while True:

    value = input(
        "Enter Item ID: "
    )

    if value == "0":
        break

    item_id = int(value)

    item = find_item(
        item_id
    )

    if item is not None:

        tree.insert(item)

    else:

        print(
            "Item ID not found in dataset."
        )


# ==================================================
# SEARCH
# ==================================================

if tree.root is not None:

    search_id = int(
        input(
            "\nEnter Item ID to search: "
        )
    )

    show_tree(
        tree,
        search_id
    )

else:

    print(
        "\nNo items were entered."
    )