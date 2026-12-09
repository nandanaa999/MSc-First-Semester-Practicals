import tkinter as tk


class TreeNode:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None


class BinaryTree:
    def __init__(self):
        self.root = None

    # Insert a value level by level
    def insert(self, data):
        new_node = TreeNode(data)

        # If tree is empty, value becomes root
        if self.root is None:
            self.root = new_node
            print(f"Inserted '{data}' as root.")
            return

        # Queue for level-order insertion
        queue = [self.root]

        while queue:
            current = queue.pop(0)

            # Check left position
            if current.left is None:
                current.left = new_node
                print(
                    f"Inserted '{data}' as left child "
                    f"of '{current.data}'."
                )
                return
            else:
                queue.append(current.left)

            # Check right position
            if current.right is None:
                current.right = new_node
                print(
                    f"Inserted '{data}' as right child "
                    f"of '{current.data}'."
                )
                return
            else:
                queue.append(current.right)

    # Display tree using level-order traversal
    def display(self):
        if self.root is None:
            print("Tree is empty.")
            return

        print("\nBinary Tree Level Order:")

        queue = [self.root]

        while queue:
            current = queue.pop(0)
            print(current.data, end=" -> ")

            if current.left is not None:
                queue.append(current.left)

            if current.right is not None:
                queue.append(current.right)

        print()

    # Preorder: Root -> Left -> Right
    def preorder(self, node):
        if node is not None:
            print(node.data, end=" -> ")
            self.preorder(node.left)
            self.preorder(node.right)

    # Inorder: Left -> Root -> Right
    def inorder(self, node):
        if node is not None:
            self.inorder(node.left)
            print(node.data, end=" -> ")
            self.inorder(node.right)

    # Postorder: Left -> Right -> Root
    def postorder(self, node):
        if node is not None:
            self.postorder(node.left)
            self.postorder(node.right)
            print(node.data, end=" -> ")


# -------------------------------------------------
# SIMPLE GRAPHICAL REPRESENTATION
# -------------------------------------------------

def draw_tree(canvas, node, x, y, gap):

    if node is None:
        return

    radius = 35

    # Left child
    if node.left is not None:
        canvas.create_line(
            x, y + radius,
            x - gap, y + 80 - radius,
            width=2
        )

        draw_tree(
            canvas,
            node.left,
            x - gap,
            y + 80,
            gap // 2
        )

    # Right child
    if node.right is not None:
        canvas.create_line(
            x, y + radius,
            x + gap, y + 80 - radius,
            width=2
        )

        draw_tree(
            canvas,
            node.right,
            x + gap,
            y + 80,
            gap // 2
        )

    # Circle
    canvas.create_oval(
        x - radius,
        y - radius,
        x + radius,
        y + radius,
        width=2
    )

    # Value
    canvas.create_text(
        x,
        y,
        text=node.data,
        font=("Arial", 11, "bold")
    )


def show_tree(tree):

    window = tk.Tk()
    window.title("StyleRent - Binary Tree")
    window.geometry("900x650")

    tk.Label(
        window,
        text="StyleRent - Binary Tree",
        font=("Arial", 18, "bold")
    ).pack(pady=10)

    canvas = tk.Canvas(
        window,
        width=850,
        height=430
    )
    canvas.pack()

    # Draw tree
    draw_tree(
        canvas,
        tree.root,
        425,
        50,
        200
    )

    # Get traversal values
    preorder = []
    inorder = []
    postorder = []

    def get_preorder(node):
        if node:
            preorder.append(str(node.data))
            get_preorder(node.left)
            get_preorder(node.right)

    def get_inorder(node):
        if node:
            get_inorder(node.left)
            inorder.append(str(node.data))
            get_inorder(node.right)

    def get_postorder(node):
        if node:
            get_postorder(node.left)
            get_postorder(node.right)
            postorder.append(str(node.data))

    get_preorder(tree.root)
    get_inorder(tree.root)
    get_postorder(tree.root)

    # Traversals below tree
    tk.Label(
        window,
        text="Preorder:  " + " -> ".join(preorder),
        font=("Arial", 11)
    ).pack()

    tk.Label(
        window,
        text="Inorder:   " + " -> ".join(inorder),
        font=("Arial", 11)
    ).pack()

    tk.Label(
        window,
        text="Postorder: " + " -> ".join(postorder),
        font=("Arial", 11)
    ).pack(pady=5)

    window.mainloop()


# -------------------------------------------------
# CREATE BINARY TREE
# -------------------------------------------------

tree = BinaryTree()

print("\n===== StyleRent Binary Tree =====")
print("\nEnter values to insert.")
print("Enter 0 when you are finished.\n")


while True:

    value = input("Enter value: ")

    if value == "0":
        break

    tree.insert(value)


# Display constructed tree
print("\n===== Binary Tree =====")
tree.display()


# Preorder
print("\n===== Preorder Traversal =====")
tree.preorder(tree.root)


# Inorder
print("\n\n===== Inorder Traversal =====")
tree.inorder(tree.root)


# Postorder
print("\n\n===== Postorder Traversal =====")
tree.postorder(tree.root)

print()


# Show graphical representation
if tree.root is not None:
    show_tree(tree)