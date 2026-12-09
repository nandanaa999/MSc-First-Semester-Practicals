import tkinter as tk
from tkinter import ttk
from dataset import get_sample_clothing_items


# ============================================================
# COLORS
# ============================================================

BG = "#F4F6FA"
WHITE = "#FFFFFF"

SIDEBAR = "#111827"
SIDEBAR_ACTIVE = "#1F2937"

NAVY = "#172033"
BLUE = "#4F46E5"
BLUE_LIGHT = "#EEF2FF"

TEXT = "#334155"
MUTED = "#94A3B8"
BORDER = "#E2E8F0"

GREEN = "#16A34A"
ORANGE = "#EA580C"
PURPLE = "#7C3AED"


# ============================================================
# STYLERENT DASHBOARD
# ============================================================

class StyleRentDashboard:

    def __init__(self, root):

        self.root = root

        # Fixed window size
        self.root.title("StyleRent | DSA Project")
        self.root.geometry("1280x760")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        # Load complete dataset
        self.clothes = get_sample_clothing_items()

        self.setup_styles()
        self.create_layout()

    # ========================================================
    # STYLES
    # ========================================================

    def setup_styles(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=27,
            font=("Arial", 9)
        )

        style.configure(
            "Treeview.Heading",
            background="#EEF2F7",
            foreground=NAVY,
            relief="flat",
            font=("Arial", 9, "bold")
        )

        style.map(
            "Treeview",
            background=[
                ("selected", BLUE_LIGHT)
            ],
            foreground=[
                ("selected", NAVY)
            ]
        )

    # ========================================================
    # MAIN LAYOUT
    # ========================================================

    def create_layout(self):

        # Sidebar
        self.sidebar = tk.Frame(
            self.root,
            bg=SIDEBAR,
            width=220
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # Main content
        self.content = tk.Frame(
            self.root,
            bg=BG
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.create_sidebar()
        self.create_home()

    # ========================================================
    # SIDEBAR
    # ========================================================

    def create_sidebar(self):

        # ----------------------------------------------------
        # LOGO
        # ----------------------------------------------------

        logo = tk.Frame(
            self.sidebar,
            bg=SIDEBAR
        )

        logo.pack(
            fill="x",
            padx=25,
            pady=(30, 35)
        )

        tk.Label(
            logo,
            text="✦",
            bg=SIDEBAR,
            fg="#A5B4FC",
            font=("Arial", 23, "bold")
        ).pack(
            side="left"
        )

        brand = tk.Frame(
            logo,
            bg=SIDEBAR
        )

        brand.pack(
            side="left",
            padx=(9, 0)
        )

        tk.Label(
            brand,
            text="StyleRent",
            bg=SIDEBAR,
            fg=WHITE,
            font=("Arial", 18, "bold")
        ).pack(
            anchor="w"
        )

        tk.Label(
            brand,
            text="DSA PROJECT",
            bg=SIDEBAR,
            fg="#94A3B8",
            font=("Arial", 8, "bold")
        ).pack(
            anchor="w"
        )

        # ----------------------------------------------------
        # NAVIGATION
        # ----------------------------------------------------

        self.nav_buttons = {}

        self.add_nav_button(
            "⌂",
            "HOME",
            self.create_home
        )

        self.add_nav_button(
            "▣",
            "PHASE 1",
            self.create_phase1
        )

        self.add_nav_button(
            "◇",
            "PHASE 2",
            self.create_phase2
        )

        self.add_nav_button(
            "⌁",
            "PHASE 3",
            self.create_phase3
        )

        self.add_nav_button(
            "ⓘ",
            "ABOUT",
            self.create_about
        )

        # ----------------------------------------------------
        # FOOTER
        # ----------------------------------------------------

        footer = tk.Frame(
            self.sidebar,
            bg=SIDEBAR
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=22,
            pady=20
        )

        tk.Frame(
            footer,
            height=1,
            bg="#273244"
        ).pack(
            fill="x",
            pady=(0, 12)
        )

        tk.Label(
            footer,
            text="Rental Clothing Platform",
            bg=SIDEBAR,
            fg="#64748B",
            font=("Arial", 8)
        ).pack(
            anchor="w"
        )

        tk.Label(
            footer,
            text="Data Structures using Python",
            bg=SIDEBAR,
            fg="#94A3B8",
            font=("Arial", 8)
        ).pack(
            anchor="w",
            pady=(3, 0)
        )

    # ========================================================
    # NAVIGATION BUTTON
    # ========================================================

    def add_nav_button(
        self,
        icon,
        text,
        command
    ):

        button = tk.Frame(
            self.sidebar,
            bg=SIDEBAR,
            height=45,
            cursor="hand2"
        )

        button.pack(
            fill="x",
            padx=12,
            pady=3
        )

        button.pack_propagate(False)

        icon_label = tk.Label(
            button,
            text=icon,
            bg=SIDEBAR,
            fg="#94A3B8",
            font=("Arial", 14)
        )

        icon_label.pack(
            side="left",
            padx=(14, 12)
        )

        text_label = tk.Label(
            button,
            text=text,
            bg=SIDEBAR,
            fg="#CBD5E1",
            font=("Arial", 9, "bold")
        )

        text_label.pack(
            side="left"
        )

        self.nav_buttons[text] = button

        def click(event=None):

            command()
            self.set_active(text)

        button.bind(
            "<Button-1>",
            click
        )

        icon_label.bind(
            "<Button-1>",
            click
        )

        text_label.bind(
            "<Button-1>",
            click
        )

    # ========================================================
    # ACTIVE NAVIGATION
    # ========================================================

    def set_active(self, name):

        for button_name, button in self.nav_buttons.items():

            if button_name == name:

                button.configure(
                    bg=SIDEBAR_ACTIVE
                )

                for child in button.winfo_children():

                    child.configure(
                        bg=SIDEBAR_ACTIVE
                    )

                button.winfo_children()[0].configure(
                    fg="#A5B4FC"
                )

                button.winfo_children()[1].configure(
                    fg=WHITE
                )

            else:

                button.configure(
                    bg=SIDEBAR
                )

                for child in button.winfo_children():

                    child.configure(
                        bg=SIDEBAR
                    )

                button.winfo_children()[0].configure(
                    fg="#94A3B8"
                )

                button.winfo_children()[1].configure(
                    fg="#CBD5E1"
                )

    # ========================================================
    # CLEAR CONTENT
    # ========================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    # ========================================================
    # PAGE HEADER
    # ========================================================

    def page_header(
        self,
        title,
        subtitle
    ):

        header = tk.Frame(
            self.content,
            bg=BG
        )

        header.pack(
            fill="x",
            padx=32,
            pady=(24, 12)
        )

        tk.Label(
            header,
            text=title,
            bg=BG,
            fg=NAVY,
            font=("Arial", 23, "bold")
        ).pack(
            anchor="w"
        )

        tk.Label(
            header,
            text=subtitle,
            bg=BG,
            fg=MUTED,
            font=("Arial", 9)
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

    # ========================================================
    # CARD
    # ========================================================

    def card(
        self,
        parent,
        **kwargs
    ):

        return tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
            **kwargs
        )

    # ========================================================
    # HOME
    # ========================================================

    def create_home(self):

        self.clear_content()
        self.set_active("HOME")

        # ----------------------------------------------------
        # HEADER
        # ----------------------------------------------------

        self.page_header(
            "Welcome to StyleRent",
            "Rental Clothing Platform  •  Data Structures using Python"
        )

        # ----------------------------------------------------
        # DARK BANNER
        # ----------------------------------------------------

        banner = tk.Frame(
            self.content,
            bg=NAVY,
            height=95
        )

        banner.pack(
            fill="x",
            padx=32
        )

        banner.pack_propagate(False)

        left = tk.Frame(
            banner,
            bg=NAVY
        )

        left.pack(
            side="left",
            padx=24,
            pady=15
        )

        tk.Label(
            left,
            text="Manage • Search • Process • Analyze",
            bg=NAVY,
            fg=WHITE,
            font=("Arial", 15, "bold")
        ).pack(
            anchor="w"
        )

        tk.Label(
            left,
            text="Explore how data structures and algorithms power the StyleRent platform.",
            bg=NAVY,
            fg="#CBD5E1",
            font=("Arial", 8)
        ).pack(
            anchor="w",
            pady=(5, 0)
        )

        tk.Label(
            banner,
            text="DSA",
            bg="#24304A",
            fg="#A5B4FC",
            font=("Arial", 25, "bold")
        ).pack(
            side="right",
            padx=25
        )

        # ----------------------------------------------------
        # STATISTICS
        # ----------------------------------------------------

        stats = tk.Frame(
            self.content,
            bg=BG
        )

        stats.pack(
            fill="x",
            padx=32,
            pady=13
        )

        for column in range(4):

            stats.grid_columnconfigure(
                column,
                weight=1,
                uniform="statistics"
            )

        total = len(self.clothes)

        available = sum(
            1
            for item in self.clothes
            if item.status == "Available"
        )

        rented = sum(
            1
            for item in self.clothes
            if item.status == "Rented"
        )

        maintenance = sum(
            1
            for item in self.clothes
            if item.status == "Maintenance"
        )

        self.create_stat(
            stats,
            0,
            "DATASET",
            total,
            "Clothing items",
            BLUE
        )

        self.create_stat(
            stats,
            1,
            "AVAILABLE",
            available,
            "Ready for rental",
            GREEN
        )

        self.create_stat(
            stats,
            2,
            "RENTED",
            rented,
            "Currently rented",
            ORANGE
        )

        self.create_stat(
            stats,
            3,
            "MAINTENANCE",
            maintenance,
            "Under maintenance",
            PURPLE
        )

        # ----------------------------------------------------
        # LOWER SECTION
        # ----------------------------------------------------

        body = tk.Frame(
            self.content,
            bg=BG,
            height=390
        )

        body.pack(
            fill="x",
            padx=32
        )

        body.pack_propagate(False)

        body.grid_columnconfigure(
            0,
            weight=1,
            uniform="lower"
        )

        body.grid_columnconfigure(
            1,
            weight=1,
            uniform="lower"
        )

        body.grid_rowconfigure(
            0,
            weight=1
        )

        # ----------------------------------------------------
        # LEFT SIDE
        # ----------------------------------------------------

        left_side = tk.Frame(
            body,
            bg=BG
        )

        left_side.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        # DSA IMPLEMENTATION CARD
        dsa_card = self.card(
            left_side,
            height=265
        )

        dsa_card.pack(
            fill="x"
        )

        dsa_card.pack_propagate(False)

        self.create_dsa_content(
            dsa_card
        )

        # CATEGORY CARD
        category_card = self.card(
            left_side,
            height=112
        )

        category_card.pack(
            fill="x",
            pady=(10, 0)
        )

        category_card.pack_propagate(False)

        self.create_category_content(
            category_card
        )

        # ----------------------------------------------------
        # RIGHT SIDE - DATASET
        # ----------------------------------------------------

        right_card = self.card(
            body
        )

        right_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 0)
        )

        self.create_dataset_content(
            right_card
        )

    # ========================================================
    # STAT CARD
    # ========================================================

    def create_stat(
        self,
        parent,
        column,
        title,
        value,
        description,
        accent
    ):

        box = self.card(
            parent,
            height=78
        )

        box.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=3
        )

        box.grid_propagate(False)

        top = tk.Frame(
            box,
            bg=WHITE
        )

        top.pack(
            fill="x",
            padx=13,
            pady=(8, 0)
        )

        tk.Label(
            top,
            text=title,
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 7, "bold")
        ).pack(
            side="left"
        )

        tk.Label(
            top,
            text="●",
            bg=WHITE,
            fg=accent,
            font=("Arial", 7)
        ).pack(
            side="right"
        )

        tk.Label(
            box,
            text=str(value),
            bg=WHITE,
            fg=NAVY,
            font=("Arial", 19, "bold")
        ).pack(
            anchor="w",
            padx=13
        )

        tk.Label(
            box,
            text=description,
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 7)
        ).pack(
            anchor="w",
            padx=13
        )

    # ========================================================
    # DSA IMPLEMENTATION
    # ========================================================

    def create_dsa_content(self, parent):

        tk.Label(
            parent,
            text="DSA IMPLEMENTATION",
            bg=WHITE,
            fg=NAVY,
            font=("Arial", 11, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(16, 2)
        )

        tk.Label(
            parent,
            text="Core data structures and algorithms used in the project.",
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 8)
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        phases = [
            (
                "01",
                "PHASE 1",
                "Linear Structures",
                "Linked List  •  Stack  •  Queue  •  Infix/Postfix"
            ),
            (
                "02",
                "PHASE 2",
                "Trees & Graphs",
                "Binary Tree  •  BST  •  Graph  •  BFS"
            ),
            (
                "03",
                "PHASE 3",
                "Searching & Sorting",
                "Linear Search  •  Binary Search  •  Sorting  •  Heap"
            )
        ]

        for number, phase, title, details in phases:

            row = tk.Frame(
                parent,
                bg=WHITE
            )

            row.pack(
                fill="x",
                padx=20,
                pady=6
            )

            tk.Label(
                row,
                text=number,
                bg=BLUE_LIGHT,
                fg=BLUE,
                font=("Arial", 8, "bold"),
                width=4,
                height=2
            ).pack(
                side="left"
            )

            info = tk.Frame(
                row,
                bg=WHITE
            )

            info.pack(
                side="left",
                padx=11
            )

            tk.Label(
                info,
                text=f"{phase}  •  {title}",
                bg=WHITE,
                fg=TEXT,
                font=("Arial", 9, "bold")
            ).pack(
                anchor="w"
            )

            tk.Label(
                info,
                text=details,
                bg=WHITE,
                fg=MUTED,
                font=("Arial", 7)
            ).pack(
                anchor="w",
                pady=(2, 0)
            )

    # ========================================================
    # CLOTHING CATEGORIES
    # ========================================================

    def create_category_content(self, parent):

        tk.Label(
            parent,
            text="CLOTHING CATEGORIES",
            bg=WHITE,
            fg=NAVY,
            font=("Arial", 9, "bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(10, 3)
        )

        # Count categories directly from the dataset
        category_counts = {}

        for item in self.clothes:

            category = item.category

            if category not in category_counts:
                category_counts[category] = 0

            category_counts[category] += 1

        total = len(self.clothes)

        # Create one row for every category
        for category, count in category_counts.items():

            row = tk.Frame(
                parent,
                bg=WHITE
            )

            row.pack(
                fill="x",
                padx=18,
                pady=2
            )

            # Category name
            tk.Label(
                row,
                text=category,
                bg=WHITE,
                fg=TEXT,
                font=("Arial", 8, "bold"),
                width=9,
                anchor="w"
            ).pack(
                side="left"
            )

            # Bar background
            bar_background = tk.Frame(
                row,
                bg="#E8ECF3",
                height=8,
                width=190
            )

            bar_background.pack(
                side="left",
                padx=(4, 8)
            )

            bar_background.pack_propagate(False)

            # Percentage
            percentage = count / total

            bar_width = max(
                5,
                int(190 * percentage)
            )

            bar = tk.Frame(
                bar_background,
                bg=BLUE,
                height=8,
                width=bar_width
            )

            bar.pack(
                side="left"
            )

            # Count
            tk.Label(
                row,
                text=f"{count}",
                bg=WHITE,
                fg=NAVY,
                font=("Arial", 8, "bold")
            ).pack(
                side="left"
            )

    # ========================================================
    # DATASET OVERVIEW
    # ========================================================

    def create_dataset_content(self, parent):

        tk.Label(
            parent,
            text="DATASET OVERVIEW",
            bg=WHITE,
            fg=NAVY,
            font=("Arial", 11, "bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 3)
        )

        tk.Label(
            parent,
            text="Sample clothing records used throughout the project",
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 8)
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 9)
        )

        # ----------------------------------------------------
        # TABLE
        # ----------------------------------------------------

        table_frame = tk.Frame(
            parent,
            bg=WHITE
        )

        table_frame.pack(
            fill="x",
            padx=15
        )

        columns = (
            "ID",
            "Name",
            "Category",
            "Rate",
            "Status"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        # Headings
        tree.heading(
            "ID",
            text="ID"
        )

        tree.heading(
            "Name",
            text="Name"
        )

        tree.heading(
            "Category",
            text="Category"
        )

        tree.heading(
            "Rate",
            text="Rate"
        )

        tree.heading(
            "Status",
            text="Status"
        )

        # Column widths
        tree.column(
            "ID",
            width=45,
            minwidth=45,
            stretch=False,
            anchor="center"
        )

        tree.column(
            "Name",
            width=175,
            minwidth=160,
            stretch=False,
            anchor="w"
        )

        tree.column(
            "Category",
            width=90,
            minwidth=80,
            stretch=False,
            anchor="w"
        )

        tree.column(
            "Rate",
            width=70,
            minwidth=65,
            stretch=False,
            anchor="center"
        )

        tree.column(
            "Status",
            width=90,
            minwidth=80,
            stretch=False,
            anchor="w"
        )

        # ----------------------------------------------------
        # SHOW FIRST 10 RECORDS
        # ----------------------------------------------------

        for item in self.clothes[:10]:

            tree.insert(
                "",
                "end",
                values=(
                    item.item_id,
                    item.name,
                    item.category,
                    f"₹{item.daily_rate}",
                    item.status
                )
            )

        # No scrollbar.
        # This is intentionally a compact preview.

        tree.pack(
            anchor="nw"
        )

    # ========================================================
    # PHASE 1
    # ========================================================

    def create_phase1(self):

        self.clear_content()
        self.set_active("PHASE 1")

        self.page_header(
            "Phase 1",
            "Core Data Handling using Linear Structures"
        )

        self.create_phase_screen(
            "PHASE 1 — LINEAR STRUCTURES",
            [
                "Linked List",
                "Stack",
                "Queue",
                "Infix to Postfix",
                "Iterative vs Recursive"
            ]
        )

    # ========================================================
    # PHASE 2
    # ========================================================

    def create_phase2(self):

        self.clear_content()
        self.set_active("PHASE 2")

        self.page_header(
            "Phase 2",
            "Structured Data Representation using Trees and Graphs"
        )

        self.create_phase_screen(
            "PHASE 2 — TREES & GRAPHS",
            [
                "Binary Tree",
                "Tree Traversals",
                "Binary Search Tree",
                "Graph",
                "BFS"
            ]
        )

    # ========================================================
    # PHASE 3
    # ========================================================

    def create_phase3(self):

        self.clear_content()
        self.set_active("PHASE 3")

        self.page_header(
            "Phase 3",
            "Data Processing using Searching and Sorting"
        )

        self.create_phase_screen(
            "PHASE 3 — SEARCHING & SORTING",
            [
                "Linear Search",
                "Binary Search",
                "Insertion Sort",
                "Heap",
                "Priority Processing"
            ]
        )

    # ========================================================
    # PHASE SCREEN
    # ========================================================

    def create_phase_screen(
        self,
        heading,
        modules
    ):

        card = self.card(
            self.content
        )

        card.pack(
            fill="x",
            padx=32
        )

        tk.Label(
            card,
            text=heading,
            bg=WHITE,
            fg=BLUE,
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 10)
        )

        for index, module in enumerate(modules):

            row = tk.Frame(
                card,
                bg=WHITE
            )

            row.pack(
                fill="x",
                padx=22,
                pady=6
            )

            tk.Label(
                row,
                text=f"{index + 1:02d}",
                bg=BLUE_LIGHT,
                fg=BLUE,
                font=("Arial", 8, "bold"),
                width=4,
                height=2
            ).pack(
                side="left"
            )

            tk.Label(
                row,
                text=module,
                bg=WHITE,
                fg=NAVY,
                font=("Arial", 10, "bold")
            ).pack(
                side="left",
                padx=13
            )

        tk.Label(
            card,
            text="Interactive controls will be connected to the actual project module.",
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 8)
        ).pack(
            anchor="w",
            padx=22,
            pady=(10, 20)
        )

    # ========================================================
    # ABOUT
    # ========================================================

    def create_about(self):

        self.clear_content()
        self.set_active("ABOUT")

        self.page_header(
            "About the Project",
            "StyleRent Rental Clothing Platform"
        )

        card = self.card(
            self.content
        )

        card.pack(
            fill="x",
            padx=32
        )

        tk.Label(
            card,
            text="STYLERENT",
            bg=WHITE,
            fg=BLUE,
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 5)
        )

        tk.Label(
            card,
            text="Rental Clothing Platform",
            bg=WHITE,
            fg=NAVY,
            font=("Arial", 19, "bold")
        ).pack(
            anchor="w",
            padx=22
        )

        tk.Label(
            card,
            text=(
                "A Data Structures using Python project demonstrating "
                "linear structures, trees, graphs, searching, sorting "
                "and priority processing using a clothing rental dataset."
            ),
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 9),
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w",
            padx=22,
            pady=(9, 22)
        )

        details = [
            ("PROJECT", "StyleRent Rental Clothing Platform"),
            ("LANGUAGE", "Python"),
            ("DATASET", f"{len(self.clothes)} clothing records"),
            ("COURSE", "Data Structures using Python")
        ]

        for label, value in details:

            row = tk.Frame(
                card,
                bg=WHITE
            )

            row.pack(
                fill="x",
                padx=22,
                pady=4
            )

            tk.Label(
                row,
                text=label,
                bg=WHITE,
                fg=MUTED,
                font=("Arial", 8, "bold"),
                width=12,
                anchor="w"
            ).pack(
                side="left"
            )

            tk.Label(
                row,
                text=value,
                bg=WHITE,
                fg=TEXT,
                font=("Arial", 9)
            ).pack(
                side="left"
            )


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = StyleRentDashboard(root)

    root.mainloop()