import tkinter as tk


# ==================================================
# GRAPH
# ==================================================

class Graph:

    def __init__(self):
        self.graph = {}


    # ------------------------------------------------
    # ADD VERTEX
    # ------------------------------------------------

    def add_vertex(self, vertex):

        if vertex not in self.graph:

            self.graph[vertex] = []


    # ------------------------------------------------
    # ADD EDGE
    # ------------------------------------------------

    def add_edge(self, vertex1, vertex2):

        self.graph[vertex1].append(vertex2)
        self.graph[vertex2].append(vertex1)


    # ------------------------------------------------
    # DISPLAY ADJACENCY LIST
    # ------------------------------------------------

    def display_graph(self):

        print("\n===== Adjacency List =====")

        for vertex in self.graph:

            print(
                vertex,
                "->",
                self.graph[vertex]
            )


    # ------------------------------------------------
    # BFS
    # ------------------------------------------------

    def bfs(self, start):

        visited = []
        queue = [start]

        visited.append(start)

        print("\n===== BFS Traversal =====")

        while queue:

            current = queue.pop(0)

            print(
                current,
                end=" -> "
            )

            for neighbour in self.graph[current]:

                if neighbour not in visited:

                    visited.append(neighbour)

                    queue.append(neighbour)

        print()

        return visited


# ==================================================
# GRAPHICAL REPRESENTATION
# ==================================================

def show_graph(graph, start, bfs_result):

    window = tk.Tk()

    window.title(
        "StyleRent - Graph"
    )

    window.geometry(
        "1000x750"
    )


    # ------------------------------------------------
    # TITLE
    # ------------------------------------------------

    tk.Label(
        window,
        text="StyleRent - Graph Representation",
        font=("Arial", 20, "bold")
    ).pack(pady=10)


    # ------------------------------------------------
    # CANVAS
    # ------------------------------------------------

    canvas = tk.Canvas(
        window,
        width=950,
        height=500
    )

    canvas.pack()


    # ------------------------------------------------
    # FIND BFS LEVELS
    # ------------------------------------------------

    levels = {}

    levels[start] = 0

    queue = [start]

    while queue:

        current = queue.pop(0)

        for neighbour in graph.graph[current]:

            if neighbour not in levels:

                levels[neighbour] = (
                    levels[current] + 1
                )

                queue.append(neighbour)


    # ------------------------------------------------
    # GROUP VERTICES BY LEVEL
    # ------------------------------------------------

    level_groups = {}

    for vertex in levels:

        level = levels[vertex]

        if level not in level_groups:

            level_groups[level] = []

        level_groups[level].append(vertex)


    # ------------------------------------------------
    # POSITION VERTICES
    # ------------------------------------------------

    positions = {}

    canvas_width = 950

    level_height = 140

    start_y = 80

    node_radius = 40


    for level in sorted(level_groups):

        vertices = level_groups[level]

        count = len(vertices)

        spacing = (
            canvas_width
            / (count + 1)
        )


        for i, vertex in enumerate(vertices):

            x = spacing * (i + 1)

            y = (
                start_y
                + level * level_height
            )

            positions[vertex] = (
                x,
                y
            )


    # ------------------------------------------------
    # DRAW CONNECTIONS
    # ------------------------------------------------

    drawn_edges = set()

    for vertex in graph.graph:

        if vertex not in positions:

            continue

        x1, y1 = positions[vertex]


        for neighbour in graph.graph[vertex]:

            if neighbour not in positions:

                continue

            x2, y2 = positions[neighbour]


            edge = tuple(
                sorted(
                    [vertex, neighbour]
                )
            )


            if edge in drawn_edges:

                continue


            drawn_edges.add(edge)


            # Calculate direction

            dx = x2 - x1
            dy = y2 - y1

            distance = (
                (dx ** 2 + dy ** 2)
                ** 0.5
            )


            if distance == 0:

                continue


            # Make line stop at circle

            start_x = (
                x1
                + dx / distance
                * node_radius
            )

            start_y_line = (
                y1
                + dy / distance
                * node_radius
            )


            end_x = (
                x2
                - dx / distance
                * node_radius
            )

            end_y = (
                y2
                - dy / distance
                * node_radius
            )


            canvas.create_line(
                start_x,
                start_y_line,
                end_x,
                end_y,
                width=2
            )


    # ------------------------------------------------
    # DRAW VERTICES
    # ------------------------------------------------

    for vertex in positions:

        x, y = positions[vertex]


        canvas.create_oval(
            x - node_radius,
            y - node_radius,
            x + node_radius,
            y + node_radius,
            width=2
        )


        canvas.create_text(
            x,
            y,
            text=vertex,
            font=("Arial", 11, "bold")
        )


    # ------------------------------------------------
    # BFS RESULT
    # ------------------------------------------------

    tk.Label(
        window,
        text=(
            "BFS Traversal: "
            + " -> ".join(bfs_result)
        ),
        font=("Arial", 12, "bold")
    ).pack(
        pady=10
    )


    # ------------------------------------------------
    # ADJACENCY LIST
    # ------------------------------------------------

    adjacency_text = "Adjacency List\n\n"


    for vertex in graph.graph:

        adjacency_text += (
            str(vertex)
            + " -> "
            + str(graph.graph[vertex])
            + "\n"
        )


    tk.Label(
        window,
        text=adjacency_text,
        font=("Arial", 10),
        justify="left"
    ).pack()


    window.mainloop()


# ==================================================
# CREATE GRAPH
# ==================================================

graph = Graph()


# ==================================================
# ENTER VERTICES
# ==================================================

print("\n========================================")
print("          STYLERENT GRAPH")
print("========================================")

print("\nEnter vertices one by one.")
print("Enter 0 when you are finished.\n")


while True:

    vertex = input(
        "Enter vertex: "
    ).strip()


    if vertex == "0":

        break


    if vertex == "":

        print(
            "Vertex cannot be empty."
        )

        continue


    graph.add_vertex(
        vertex
    )


# ==================================================
# ENTER CONNECTIONS
# ==================================================

print("\n========================================")
print("          ADD CONNECTIONS")
print("========================================")

print(
    "\nEnter two vertices to create a connection."
)

print(
    "Enter 0 as the first vertex when finished.\n"
)


while True:

    print(
        "\nAvailable vertices:",
        ", ".join(
            graph.graph.keys()
        )
    )


    vertex1 = input(
        "Enter first vertex: "
    ).strip()


    if vertex1 == "0":

        break


    if vertex1 not in graph.graph:

        print(
            "Invalid vertex."
        )

        continue


    vertex2 = input(
        "Enter second vertex: "
    ).strip()


    if vertex2 not in graph.graph:

        print(
            "Invalid vertex."
        )

        continue


    if vertex1 == vertex2:

        print(
            "A vertex cannot connect to itself."
        )

        continue


    if vertex2 in graph.graph[vertex1]:

        print(
            "This connection already exists."
        )

        continue


    graph.add_edge(
        vertex1,
        vertex2
    )


    print(
        "Connection added:",
        vertex1,
        "<->",
        vertex2
    )


# ==================================================
# DISPLAY ADJACENCY LIST
# ==================================================

graph.display_graph()


# ==================================================
# BFS
# ==================================================

if len(graph.graph) == 0:

    print(
        "\nNo vertices were entered."
    )

else:

    start = input(
        "\nEnter starting vertex for BFS: "
    ).strip()


    if start not in graph.graph:

        print(
            "Invalid starting vertex."
        )

    else:

        bfs_result = graph.bfs(
            start
        )


        # Show graphical representation

        show_graph(
            graph,
            start,
            bfs_result
        )