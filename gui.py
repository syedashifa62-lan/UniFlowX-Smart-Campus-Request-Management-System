"""
UniFlowX GUI
Professional administrative interface with Light / Dark theme support.
"""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
import time
import random

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None  # type: ignore
    ImageTk = None  # type: ignore

from models import (
    Request, Staff, Resource, CATEGORIES, STATUSES, PRIORITIES,
    URGENCY_LEVELS, SEVERITY_LEVELS, now_iso,
)
from logic import CampusFlowApp, is_overdue, calculate_priority
from dsa import quick_sort, merge_sort, linear_search, HashTable


# ---------------------------------------------------------------------------
# Theme Palettes
# ---------------------------------------------------------------------------
LIGHT_THEME = {
    "sidebar_bg": "#0f172a",
    "sidebar_hover": "#1e293b",
    "sidebar_active": "#1d4ed8",
    "sidebar_text": "#94a3b8",
    "sidebar_text_active": "#ffffff",
    "header_bg": "#ffffff",
    "workspace_bg": "#f1f5f9",
    "card_bg": "#ffffff",
    "card_border": "#e2e8f0",
    "text_primary": "#0f172a",
    "text_secondary": "#64748b",
    "accent": "#2563eb",
    "accent_hover": "#1d4ed8",
    "success": "#16a34a",
    "warning": "#d97706",
    "danger": "#dc2626",
    "critical": "#b91c1c",
    "info": "#0284c7",
    "table_header": "#1e293b",
    "table_row_alt": "#f8fafc",
    "input_bg": "#ffffff",
    "input_border": "#cbd5e1",
    "separator": "#e2e8f0",
}

DARK_THEME = {
    "sidebar_bg": "#020617",
    "sidebar_hover": "#0f172a",
    "sidebar_active": "#2563eb",
    "sidebar_text": "#94a3b8",
    "sidebar_text_active": "#ffffff",
    "header_bg": "#0f172a",
    "workspace_bg": "#020617",
    "card_bg": "#0f172a",
    "card_border": "#334155",
    "text_primary": "#f1f5f9",
    "text_secondary": "#94a3b8",
    "accent": "#3b82f6",
    "accent_hover": "#2563eb",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "critical": "#f87171",
    "info": "#38bdf8",
    "table_header": "#1e293b",
    "table_row_alt": "#0f172a",
    "input_bg": "#1e293b",
    "input_border": "#475569",
    "separator": "#1e293b",
}

COLORS = dict(LIGHT_THEME)


class CampusFlowGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.app = CampusFlowApp()
        self.current_page = "dashboard"
        self.nav_buttons: Dict[str, tk.Button] = {}
        self.content_frame: Optional[tk.Frame] = None
        self.header_title: Optional[tk.Label] = None
        self.header_datetime: Optional[tk.Label] = None
        self.alert_label: Optional[tk.Label] = None
        self.theme_btn: Optional[tk.Button] = None
        self.is_dark = False
        self.brand_labels: List[tk.Label] = []
        self.logo_label: Optional[tk.Label] = None
        self._logo_photo = None
        self.login_frame: Optional[tk.Frame] = None
        self._logged_in = False

        # Demo credentials
        self._valid_user = "ghania123@gmail.com"
        self._valid_pass = "gk1234"

        self._setup_window()
        self._show_login()

    # ------------------------------------------------------------------
    # Login Screen
    # ------------------------------------------------------------------
    def _show_login(self) -> None:
        """Full-screen centered login card shown before the main dashboard."""
        self.root.configure(bg="#0f172a")

        self.login_frame = tk.Frame(self.root, bg="#0f172a")
        self.login_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Center container
        center = tk.Frame(self.login_frame, bg="#0f172a")
        center.place(relx=0.5, rely=0.5, anchor="center")

        # Card
        card = tk.Frame(center, bg="#1e293b", padx=48, pady=40,
                        highlightbackground="#334155", highlightthickness=1)
        card.pack()

        # Logo
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_icon.png")
        if Image is not None and os.path.isfile(logo_path):
            try:
                img = Image.open(logo_path)
                # Slightly larger for login
                img = img.resize((72, 72), Image.LANCZOS if hasattr(Image, "LANCZOS") else Image.ANTIALIAS)
                self._logo_photo = ImageTk.PhotoImage(img)
                logo_lbl = tk.Label(card, image=self._logo_photo, bg="#1e293b")
                logo_lbl.pack(pady=(0, 12))
            except Exception:
                pass

        # Brand title
        tk.Label(card, text="UniFlowX", font=("Segoe UI", 26, "bold"),
                 bg="#1e293b", fg="#ffffff").pack()
        tk.Label(card, text="Smart Campus Request Management", font=("Segoe UI", 11),
                 bg="#1e293b", fg="#94a3b8").pack(pady=(2, 28))

        # Username
        tk.Label(card, text="Email / Username", font=("Segoe UI", 10),
                 bg="#1e293b", fg="#94a3b8", anchor="w").pack(fill=tk.X)
        self.login_user = tk.Entry(
            card, font=("Segoe UI", 12), bg="#0f172a", fg="#94a3b8",
            insertbackground="#f1f5f9", relief="solid", bd=1,
            highlightthickness=1, highlightbackground="#475569",
            highlightcolor="#2563eb", width=32,
        )
        self.login_user.pack(fill=tk.X, ipady=8, pady=(4, 16))
        self._user_placeholder = "Enter your email / username"
        self.login_user.insert(0, self._user_placeholder)
        self._user_has_placeholder = True

        def _user_focus_in(_e=None):
            if self._user_has_placeholder:
                self.login_user.delete(0, tk.END)
                self.login_user.config(fg="#f1f5f9")
                self._user_has_placeholder = False

        def _user_focus_out(_e=None):
            if not self.login_user.get().strip():
                self.login_user.insert(0, self._user_placeholder)
                self.login_user.config(fg="#94a3b8")
                self._user_has_placeholder = True

        self.login_user.bind("<FocusIn>", _user_focus_in)
        self.login_user.bind("<FocusOut>", _user_focus_out)

        # Password
        tk.Label(card, text="Password", font=("Segoe UI", 10),
                 bg="#1e293b", fg="#94a3b8", anchor="w").pack(fill=tk.X)

        pass_row = tk.Frame(card, bg="#1e293b")
        pass_row.pack(fill=tk.X, pady=(4, 8))

        self.login_pass = tk.Entry(
            pass_row, font=("Segoe UI", 12), bg="#0f172a", fg="#94a3b8",
            insertbackground="#f1f5f9", relief="solid", bd=1,
            highlightthickness=1, highlightbackground="#475569",
            highlightcolor="#2563eb", width=28, show="",
        )
        self.login_pass.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)

        self._pass_visible = False
        self._pass_placeholder = "Enter your password"
        self.login_pass.insert(0, self._pass_placeholder)
        self._pass_has_placeholder = True

        def _toggle_pass_visibility():
            if self._pass_has_placeholder:
                return
            self._pass_visible = not self._pass_visible
            if self._pass_visible:
                self.login_pass.config(show="")
                self._eye_btn.config(text="🙈")
            else:
                self.login_pass.config(show="•")
                self._eye_btn.config(text="👁")

        self._eye_btn = tk.Button(
            pass_row, text="👁", font=("Segoe UI", 12),
            bg="#0f172a", fg="#94a3b8", activebackground="#1e293b",
            activeforeground="#f1f5f9", bd=1, relief="solid",
            highlightthickness=0, cursor="hand2", width=3,
            command=_toggle_pass_visibility,
        )
        self._eye_btn.pack(side=tk.LEFT, padx=(6, 0), ipady=4)

        def _pass_focus_in(_e=None):
            if self._pass_has_placeholder:
                self.login_pass.delete(0, tk.END)
                self.login_pass.config(fg="#f1f5f9", show="•")
                self._pass_has_placeholder = False
                self._pass_visible = False
                self._eye_btn.config(text="👁")

        def _pass_focus_out(_e=None):
            if not self.login_pass.get().strip():
                self.login_pass.config(show="")
                self.login_pass.insert(0, self._pass_placeholder)
                self.login_pass.config(fg="#94a3b8")
                self._pass_has_placeholder = True
                self._pass_visible = False
                self._eye_btn.config(text="👁")

        self.login_pass.bind("<FocusIn>", _pass_focus_in)
        self.login_pass.bind("<FocusOut>", _pass_focus_out)

        # Error label (hidden by default)
        self.login_error = tk.Label(card, text="", font=("Segoe UI", 10),
                                    bg="#1e293b", fg="#ef4444")
        self.login_error.pack(pady=(0, 12))

        # Login button
        login_btn = tk.Button(
            card, text="Sign In", font=("Segoe UI", 12, "bold"),
            bg="#2563eb", fg="#ffffff", activebackground="#1d4ed8",
            activeforeground="#ffffff", bd=0, cursor="hand2",
            padx=24, pady=10, command=self._attempt_login,
        )
        login_btn.pack(fill=tk.X, pady=(4, 16))

        # Hint
        tk.Label(card, text="Admin Access Only", font=("Segoe UI", 9),
                 bg="#1e293b", fg="#64748b").pack()

        # Bind Enter key
        self.login_user.bind("<Return>", lambda e: self.login_pass.focus())
        self.login_pass.bind("<Return>", lambda e: self._attempt_login())
        # No auto-focus so placeholders remain visible (like Instagram / modern apps)

    def _attempt_login(self) -> None:
        user = self.login_user.get().strip()
        pwd = self.login_pass.get().strip()
        if getattr(self, "_user_has_placeholder", False):
            user = ""
        if getattr(self, "_pass_has_placeholder", False):
            pwd = ""

        if user == self._valid_user and pwd == self._valid_pass:
            self._logged_in = True
            if self.login_frame is not None:
                self.login_frame.destroy()
                self.login_frame = None
            self._build_layout()
            self._show_page("dashboard")
            self._tick_clock()
        else:
            self.login_error.config(text="Invalid email or password. Please try again.")
            # Reset password field to placeholder
            self.login_pass.delete(0, tk.END)
            self.login_pass.config(show="", fg="#94a3b8")
            self.login_pass.insert(0, self._pass_placeholder)
            self._pass_has_placeholder = True
            self._pass_visible = False
            if hasattr(self, "_eye_btn"):
                self._eye_btn.config(text="👁")
            self.login_pass.focus_set()

    # ------------------------------------------------------------------
    # Window & Layout Shell
    # ------------------------------------------------------------------
    def _setup_window(self) -> None:
        self.root.title("UniFlowX — Smart Campus Request Management")
        self.root.geometry("1280x800")
        self.root.minsize(1100, 700)
        self.root.configure(bg=COLORS["workspace_bg"])
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass
        self._apply_ttk_style()

    def _apply_ttk_style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background=COLORS["card_bg"],
                        fieldbackground=COLORS["card_bg"],
                        foreground=COLORS["text_primary"],
                        rowheight=28,
                        font=("Segoe UI", 10),
                        borderwidth=0)
        style.map("Treeview",
                  background=[("selected", COLORS["accent"])],
                  foreground=[("selected", "#ffffff")])
        style.configure("Treeview.Heading",
                        background=COLORS["table_header"],
                        foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"),
                        relief="flat")
        style.map("Treeview.Heading", background=[("active", COLORS["accent"])])
        style.configure("TCombobox",
                        fieldbackground=COLORS["input_bg"],
                        background=COLORS["input_bg"],
                        foreground=COLORS["text_primary"],
                        padding=5,
                        arrowcolor=COLORS["text_primary"])
        style.map("TCombobox",
                  fieldbackground=[("readonly", COLORS["input_bg"]), ("!disabled", COLORS["input_bg"])],
                  foreground=[("readonly", COLORS["text_primary"]), ("!disabled", COLORS["text_primary"])],
                  selectbackground=[("readonly", COLORS["accent"])],
                  selectforeground=[("readonly", "#ffffff")])
        style.configure("Accent.TButton",
                        background=COLORS["accent"],
                        foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"),
                        padding=(12, 6))
        style.map("Accent.TButton",
                  background=[("active", COLORS["accent_hover"])])
        style.configure("Vertical.TScrollbar",
                        background=COLORS["card_border"],
                        troughcolor=COLORS["workspace_bg"],
                        arrowcolor=COLORS["text_secondary"])

    def _themed_entry(self, parent: tk.Widget, **kwargs) -> tk.Entry:
        """Create an Entry that respects the current theme (bg/fg/cursor)."""
        opts = {
            "bg": COLORS["input_bg"],
            "fg": COLORS["text_primary"],
            "insertbackground": COLORS["text_primary"],
            "selectbackground": COLORS["accent"],
            "selectforeground": "#ffffff",
            "relief": "solid",
            "bd": 1,
            "highlightthickness": 1,
            "highlightbackground": COLORS["input_border"],
            "highlightcolor": COLORS["accent"],
            "font": ("Segoe UI", 10),
        }
        opts.update(kwargs)
        return tk.Entry(parent, **opts)

    def _themed_text(self, parent: tk.Widget, **kwargs) -> tk.Text:
        """Create a Text widget that respects the current theme."""
        opts = {
            "bg": COLORS["card_bg"],
            "fg": COLORS["text_primary"],
            "insertbackground": COLORS["text_primary"],
            "relief": "solid",
            "bd": 1,
            "highlightthickness": 1,
            "highlightbackground": COLORS["card_border"],
            "font": ("Consolas", 10),
            "wrap": tk.WORD,
        }
        opts.update(kwargs)
        return tk.Text(parent, **opts)

    def _themed_label(self, parent: tk.Widget, text: str = "", **kwargs) -> tk.Label:
        """Label on workspace background with visible text in both themes."""
        opts = {
            "text": text,
            "bg": COLORS["workspace_bg"],
            "fg": COLORS["text_primary"],
            "font": ("Segoe UI", 10),
        }
        opts.update(kwargs)
        return tk.Label(parent, **opts)

    def _build_layout(self) -> None:
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=COLORS["sidebar_bg"], width=240)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Brand (logo + UniFlowX text side by side)
        self.brand_frame = tk.Frame(self.sidebar, bg=COLORS["sidebar_bg"])
        self.brand_frame.pack(fill=tk.X, pady=(24, 20), padx=16)

        self.logo_label = None
        self._logo_photo = None
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_icon.png")
        if Image is not None and os.path.isfile(logo_path):
            try:
                img = Image.open(logo_path)
                self._logo_photo = ImageTk.PhotoImage(img)
                self.logo_label = tk.Label(
                    self.brand_frame, image=self._logo_photo,
                    bg=COLORS["sidebar_bg"],
                )
                self.logo_label.pack(side=tk.LEFT, padx=(0, 10))
            except Exception:
                self.logo_label = None

        text_col = tk.Frame(self.brand_frame, bg=COLORS["sidebar_bg"])
        text_col.pack(side=tk.LEFT, fill=tk.Y, anchor="w")

        self.brand_title = tk.Label(text_col, text="UniFlowX", font=("Segoe UI", 18, "bold"),
                                    bg=COLORS["sidebar_bg"], fg="#ffffff")
        self.brand_title.pack(anchor="w")
        self.brand_sub = tk.Label(text_col, text="Smart Campus RMS", font=("Segoe UI", 9),
                                  bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"])
        self.brand_sub.pack(anchor="w")

        nav_items = [
            ("dashboard", "Dashboard"),
            ("requests", "Request Management"),
            ("submit", "Submit Request"),
            ("priority", "Priority Queue"),
            ("staff", "Staff & Assignments"),
            ("sla", "SLA Monitoring"),
            ("resources", "Resource Inventory"),
            ("map", "Campus Map & Routing"),
            ("bst", "Request Explorer"),
            ("lab", "Performance Lab"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                self.sidebar, text=f"  {label}", anchor="w",
                font=("Segoe UI", 11), bd=0, padx=16, pady=12,
                bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"],
                activebackground=COLORS["sidebar_hover"],
                activeforeground="#ffffff", cursor="hand2",
                command=lambda k=key: self._show_page(k),
            )
            btn.pack(fill=tk.X, padx=8, pady=1)
            self.nav_buttons[key] = btn

        # Thin vertical separator between sidebar and content
        self.sidebar_sep = tk.Frame(self.root, bg="#1e3a5f", width=2)
        self.sidebar_sep.pack(side=tk.LEFT, fill=tk.Y)

        # Right side: header + content
        self.right_frame = tk.Frame(self.root, bg=COLORS["workspace_bg"])
        self.right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Header
        self.header = tk.Frame(self.right_frame, bg=COLORS["header_bg"], height=60)
        self.header.pack(fill=tk.X)
        self.header.pack_propagate(False)

        self.header_title = tk.Label(self.header, text="Dashboard", font=("Segoe UI", 16, "bold"),
                                     bg=COLORS["header_bg"], fg=COLORS["text_primary"])
        self.header_title.pack(side=tk.LEFT, padx=24, pady=14)

        # Right header controls
        self.hdr_right = tk.Frame(self.header, bg=COLORS["header_bg"])
        self.hdr_right.pack(side=tk.RIGHT, padx=16)

        self.alert_label = tk.Label(self.hdr_right, text="", font=("Segoe UI", 9, "bold"),
                                    bg=COLORS["header_bg"], fg=COLORS["danger"])
        self.alert_label.pack(side=tk.LEFT, padx=(0, 16))

        self.header_datetime = tk.Label(self.hdr_right, text="", font=("Segoe UI", 10),
                                        bg=COLORS["header_bg"], fg=COLORS["text_secondary"])
        self.header_datetime.pack(side=tk.LEFT, padx=(0, 12))

        self.theme_btn = tk.Button(
            self.hdr_right, text="Dark Mode", font=("Segoe UI", 9, "bold"),
            bg=COLORS["sidebar_bg"], fg="#ffffff", bd=0, padx=12, pady=4,
            cursor="hand2", command=self._toggle_theme,
        )
        self.theme_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.refresh_btn = tk.Button(
            self.hdr_right, text="Refresh", font=("Segoe UI", 9, "bold"),
            bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=4,
            cursor="hand2", command=self._refresh_current,
        )
        self.refresh_btn.pack(side=tk.LEFT)

        # Content area with scroll
        self.content_container = tk.Frame(self.right_frame, bg=COLORS["workspace_bg"])
        self.content_container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(self.content_container, bg=COLORS["workspace_bg"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.content_container, orient="vertical", command=self.canvas.yview)
        self.scrollable = tk.Frame(self.canvas, bg=COLORS["workspace_bg"])

        self.scrollable.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.content_frame = self.scrollable

    def _on_canvas_configure(self, event: Any) -> None:
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event: Any) -> None:
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _toggle_theme(self) -> None:
        """Switch between Light and Dark theme and rebuild current page."""
        self.is_dark = not self.is_dark
        new_colors = DARK_THEME if self.is_dark else LIGHT_THEME
        COLORS.clear()
        COLORS.update(new_colors)

        # Shell colors
        self.root.configure(bg=COLORS["workspace_bg"])
        self.sidebar.configure(bg=COLORS["sidebar_bg"])
        self.brand_frame.configure(bg=COLORS["sidebar_bg"])
        self.brand_title.configure(bg=COLORS["sidebar_bg"], fg="#ffffff")
        self.brand_sub.configure(bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"])
        if self.logo_label is not None:
            self.logo_label.configure(bg=COLORS["sidebar_bg"])
        # Keep text column bg in sync if it exists
        for child in self.brand_frame.winfo_children():
            if isinstance(child, tk.Frame):
                child.configure(bg=COLORS["sidebar_bg"])
        for btn in self.nav_buttons.values():
            btn.configure(
                bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"],
                activebackground=COLORS["sidebar_hover"],
            )
        self._set_active_nav(self.current_page)

        if hasattr(self, "sidebar_sep"):
            self.sidebar_sep.configure(bg="#3b82f6" if self.is_dark else "#1e3a5f")

        self.right_frame.configure(bg=COLORS["workspace_bg"])
        self.header.configure(bg=COLORS["header_bg"])
        self.hdr_right.configure(bg=COLORS["header_bg"])
        if self.header_title:
            self.header_title.configure(bg=COLORS["header_bg"], fg=COLORS["text_primary"])
        if self.header_datetime:
            self.header_datetime.configure(bg=COLORS["header_bg"], fg=COLORS["text_secondary"])
        if self.alert_label:
            self.alert_label.configure(bg=COLORS["header_bg"], fg=COLORS["danger"])
        if self.theme_btn:
            self.theme_btn.configure(
                text="Light Mode" if self.is_dark else "Dark Mode",
                bg=COLORS["sidebar_hover"] if self.is_dark else COLORS["sidebar_bg"],
                fg="#ffffff",
            )
        if self.refresh_btn:
            self.refresh_btn.configure(bg=COLORS["accent"], fg="#ffffff")

        self.content_container.configure(bg=COLORS["workspace_bg"])
        self.canvas.configure(bg=COLORS["workspace_bg"])
        self.scrollable.configure(bg=COLORS["workspace_bg"])

        self._apply_ttk_style()
        self._show_page(self.current_page)

    def _tick_clock(self) -> None:
        if self.header_datetime:
            self.header_datetime.config(text=datetime.now().strftime("%a, %d %b %Y  %H:%M:%S"))
        metrics = self.app.dashboard_metrics()
        alerts = metrics["emergency"] + metrics["overdue"]
        if self.alert_label:
            if alerts > 0:
                self.alert_label.config(text=f"⚠ {alerts} Critical/Overdue")
            else:
                self.alert_label.config(text="")
        self.root.after(1000, self._tick_clock)

    def _set_active_nav(self, key: str) -> None:
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=COLORS["sidebar_active"], fg=COLORS["sidebar_text_active"])
            else:
                btn.config(bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"])

    def _clear_content(self) -> None:
        for w in self.content_frame.winfo_children():
            w.destroy()

    def _show_page(self, key: str) -> None:
        self.current_page = key
        self._set_active_nav(key)
        titles = {
            "dashboard": "Dashboard",
            "requests": "Request Management",
            "submit": "Submit Request",
            "priority": "Priority Queue",
            "staff": "Staff & Assignments",
            "sla": "SLA Monitoring",
            "resources": "Resource Inventory",
            "map": "Campus Map & Routing",
            "bst": "Request Explorer",
            "lab": "Performance Lab",
        }
        if self.header_title:
            self.header_title.config(text=titles.get(key, key))
        self._clear_content()
        builders = {
            "dashboard": self._build_dashboard,
            "requests": self._build_requests,
            "submit": self._build_submit,
            "priority": self._build_priority,
            "staff": self._build_staff,
            "sla": self._build_sla,
            "resources": self._build_resources,
            "map": self._build_map,
            "bst": self._build_bst,
            "lab": self._build_lab,
        }
        builders.get(key, self._build_dashboard)()

    def _refresh_current(self) -> None:
        self.app._load_all()
        self.app._rebuild_indexes()
        self._show_page(self.current_page)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _card(self, parent: tk.Widget, title: str = "", **pack) -> tk.Frame:
        card = tk.Frame(parent, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                        highlightthickness=1)
        card.pack(fill=tk.X, padx=16, pady=8, **pack)
        if title:
            tk.Label(card, text=title, font=("Segoe UI", 12, "bold"),
                     bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=16, pady=(12, 4))
        return card

    def _section_title(self, parent: tk.Widget, text: str) -> None:
        tk.Label(parent, text=text, font=("Segoe UI", 13, "bold"),
                 bg=COLORS["workspace_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=20, pady=(16, 4))

    def _priority_color(self, p: str) -> str:
        return {
            "Critical": COLORS["critical"],
            "High": COLORS["danger"],
            "Medium": COLORS["warning"],
            "Low": COLORS["info"],
        }.get(p, COLORS["text_secondary"])

    def _status_color(self, s: str) -> str:
        return {
            "Created": COLORS["info"],
            "Assigned": COLORS["accent"],
            "In Progress": COLORS["warning"],
            "Resolved": COLORS["success"],
            "Closed": COLORS["text_secondary"],
        }.get(s, COLORS["text_secondary"])

    # ------------------------------------------------------------------
    # DASHBOARD
    # ------------------------------------------------------------------
    def _build_dashboard(self) -> None:
        m = self.app.dashboard_metrics()
        parent = self.content_frame

        # Summary cards row
        cards_frame = tk.Frame(parent, bg=COLORS["workspace_bg"])
        cards_frame.pack(fill=tk.X, padx=8, pady=(12, 4))

        cards = [
            ("Total Requests", m["total"], COLORS["accent"]),
            ("Pending", m["pending"], COLORS["info"]),
            ("In Progress", m["in_progress"], COLORS["warning"]),
            ("Resolved", m["resolved"], COLORS["success"]),
            ("Emergency", m["emergency"], COLORS["critical"]),
            ("Overdue", m["overdue"], COLORS["danger"]),
        ]
        for title, val, color in cards:
            c = tk.Frame(cards_frame, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                         highlightthickness=1, width=180, height=90)
            c.pack(side=tk.LEFT, padx=8, pady=4, fill=tk.X, expand=True)
            c.pack_propagate(False)
            tk.Label(c, text=title, font=("Segoe UI", 9), bg=COLORS["card_bg"],
                     fg=COLORS["text_secondary"]).pack(anchor="w", padx=14, pady=(14, 0))
            tk.Label(c, text=str(val), font=("Segoe UI", 22, "bold"), bg=COLORS["card_bg"],
                     fg=color).pack(anchor="w", padx=14)

        # Charts row
        charts = tk.Frame(parent, bg=COLORS["workspace_bg"])
        charts.pack(fill=tk.X, padx=8, pady=4)

        # Priority distribution (canvas bars)
        pri_card = tk.Frame(charts, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                            highlightthickness=1)
        pri_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=4)
        tk.Label(pri_card, text="Requests by Priority", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(10, 4))
        self._draw_bar_chart(pri_card, m["by_priority"], {
            "Critical": COLORS["critical"], "High": COLORS["danger"],
            "Medium": COLORS["warning"], "Low": COLORS["info"],
        })

        # Status distribution
        st_card = tk.Frame(charts, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                           highlightthickness=1)
        st_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=4)
        tk.Label(st_card, text="Requests by Status", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(10, 4))
        self._draw_bar_chart(st_card, m["by_status"], {
            "Created": COLORS["info"], "Assigned": COLORS["accent"],
            "In Progress": COLORS["warning"], "Resolved": COLORS["success"], "Closed": "#64748b",
        })

        # Bottom panels
        bottom = tk.Frame(parent, bg=COLORS["workspace_bg"])
        bottom.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        # Recent requests
        recent_card = tk.Frame(bottom, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                               highlightthickness=1)
        recent_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=4)
        tk.Label(recent_card, text="Recent Requests", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(10, 4))
        if m["recent"]:
            for r in m["recent"][:6]:
                row = tk.Frame(recent_card, bg=COLORS["card_bg"])
                row.pack(fill=tk.X, padx=12, pady=2)
                tk.Label(row, text=r.request_id, font=("Segoe UI", 9, "bold"), width=12, anchor="w",
                         bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(side=tk.LEFT)
                tk.Label(row, text=r.priority, font=("Segoe UI", 9), width=8, anchor="w",
                         bg=COLORS["card_bg"], fg=self._priority_color(r.priority)).pack(side=tk.LEFT)
                tk.Label(row, text=r.status, font=("Segoe UI", 9), width=12, anchor="w",
                         bg=COLORS["card_bg"], fg=self._status_color(r.status)).pack(side=tk.LEFT)
                tk.Label(row, text=r.category[:18], font=("Segoe UI", 9),
                         bg=COLORS["card_bg"], fg=COLORS["text_secondary"]).pack(side=tk.LEFT)
        else:
            tk.Label(recent_card, text="No requests yet.", bg=COLORS["card_bg"],
                     fg=COLORS["text_secondary"]).pack(padx=12, pady=20)

        # Alerts + Resources
        right_panel = tk.Frame(bottom, bg=COLORS["workspace_bg"])
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=4)

        alert_card = tk.Frame(right_panel, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                              highlightthickness=1)
        alert_card.pack(fill=tk.X, pady=(0, 8))
        tk.Label(alert_card, text="Critical & Emergency Alerts", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["card_bg"], fg=COLORS["critical"]).pack(anchor="w", padx=12, pady=(10, 4))
        alerts = m["critical_alerts"] + [r for r in m["overdue_list"] if r not in m["critical_alerts"]]
        if alerts:
            for r in alerts[:5]:
                tk.Label(alert_card, text=f"• {r.request_id} — {r.building} ({r.priority})",
                         font=("Segoe UI", 9), bg=COLORS["card_bg"], fg=COLORS["danger"],
                         anchor="w").pack(fill=tk.X, padx=14, pady=1)
        else:
            tk.Label(alert_card, text="No active critical alerts.", bg=COLORS["card_bg"],
                     fg=COLORS["success"]).pack(padx=12, pady=12)

        # Queue overview
        q_card = tk.Frame(right_panel, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                          highlightthickness=1)
        q_card.pack(fill=tk.X, pady=(0, 8))
        tk.Label(q_card, text="Queue Status", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(10, 4))
        tk.Label(q_card, text=f"Standard Queue Length: {m['normal_queue_len']}",
                 font=("Segoe UI", 9), bg=COLORS["card_bg"], fg=COLORS["text_secondary"]).pack(anchor="w", padx=14)
        tk.Label(q_card, text=f"Priority Queue Size: {m['heap_size']}",
                 font=("Segoe UI", 9), bg=COLORS["card_bg"], fg=COLORS["text_secondary"]).pack(anchor="w", padx=14, pady=(0, 10))

        # Resources snapshot
        res_card = tk.Frame(right_panel, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                            highlightthickness=1)
        res_card.pack(fill=tk.X)
        tk.Label(res_card, text="Resource Availability", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(10, 4))
        for r in m["resources"][:5]:
            tk.Label(res_card, text=f"{r.name}: {r.available}/{r.total} available",
                     font=("Segoe UI", 9), bg=COLORS["card_bg"], fg=COLORS["text_secondary"]).pack(anchor="w", padx=14)
        tk.Label(res_card, text="", bg=COLORS["card_bg"]).pack(pady=4)

    def _draw_bar_chart(self, parent: tk.Widget, data: Dict[str, int], colors: Dict[str, str]) -> None:
        canvas = tk.Canvas(parent, height=140, bg=COLORS["card_bg"], highlightthickness=0)
        canvas.pack(fill=tk.X, padx=12, pady=(0, 12))
        if not data or max(data.values() or [0]) == 0:
            canvas.create_text(150, 70, text="No data", fill=COLORS["text_secondary"], font=("Segoe UI", 10))
            return
        max_val = max(data.values()) or 1
        keys = list(data.keys())
        bar_w = 36
        gap = 18
        total_w = len(keys) * (bar_w + gap)
        start_x = 20
        for i, k in enumerate(keys):
            v = data[k]
            h = int((v / max_val) * 90)
            x = start_x + i * (bar_w + gap)
            color = colors.get(k, COLORS["accent"])
            canvas.create_rectangle(x, 110 - h, x + bar_w, 110, fill=color, outline="")
            canvas.create_text(x + bar_w / 2, 120, text=k[:8], font=("Segoe UI", 7), fill=COLORS["text_secondary"])
            canvas.create_text(x + bar_w / 2, 110 - h - 10, text=str(v), font=("Segoe UI", 8, "bold"),
                               fill=COLORS["text_primary"])

    # ------------------------------------------------------------------
    # REQUEST MANAGEMENT
    # ------------------------------------------------------------------
    def _build_requests(self) -> None:
        parent = self.content_frame
        # Filters
        filt = tk.Frame(parent, bg=COLORS["workspace_bg"])
        filt.pack(fill=tk.X, padx=16, pady=(12, 4))

        self._themed_label(filt, text="Search:").pack(side=tk.LEFT)
        self.req_search_var = tk.StringVar()
        self._themed_entry(filt, textvariable=self.req_search_var, width=18).pack(side=tk.LEFT, padx=4)

        self._themed_label(filt, text="Status:").pack(side=tk.LEFT, padx=(12, 0))
        self.req_status_var = tk.StringVar(value="")
        ttk.Combobox(filt, textvariable=self.req_status_var, values=[""] + STATUSES, width=12,
                     state="readonly").pack(side=tk.LEFT, padx=4)

        self._themed_label(filt, text="Category:").pack(side=tk.LEFT, padx=(12, 0))
        self.req_cat_var = tk.StringVar(value="")
        ttk.Combobox(filt, textvariable=self.req_cat_var, values=[""] + CATEGORIES, width=16,
                     state="readonly").pack(side=tk.LEFT, padx=4)

        tk.Button(filt, text="Search", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=3,
                  font=("Segoe UI", 9, "bold"), cursor="hand2",
                  command=self._filter_requests).pack(side=tk.LEFT, padx=8)
        tk.Button(filt, text="Sort by Priority", bg=COLORS["sidebar_bg"], fg="#fff", bd=0, padx=10, pady=3,
                  font=("Segoe UI", 9), cursor="hand2",
                  command=lambda: self._load_request_table(self.app.sort_requests("priority"))).pack(side=tk.LEFT, padx=4)
        tk.Button(filt, text="Sort by Date", bg=COLORS["sidebar_bg"], fg="#fff", bd=0, padx=10, pady=3,
                  font=("Segoe UI", 9), cursor="hand2",
                  command=lambda: self._load_request_table(self.app.sort_requests("date"))).pack(side=tk.LEFT, padx=4)

        # Table
        table_frame = tk.Frame(parent, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                               highlightthickness=1)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=8)

        cols = ("ID", "Student", "Category", "Building", "Priority", "Status", "Submitted", "Staff")
        self.req_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=16)
        for c in cols:
            self.req_tree.heading(c, text=c)
            self.req_tree.column(c, width=110 if c != "Category" else 130, anchor="w")
        self.req_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4, pady=4)
        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.req_tree.yview)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.req_tree.configure(yscrollcommand=sb.set)
        self.req_tree.bind("<Double-1>", self._on_request_double)

        # Actions
        act = tk.Frame(parent, bg=COLORS["workspace_bg"])
        act.pack(fill=tk.X, padx=16, pady=4)
        tk.Button(act, text="View History", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=4,
                  font=("Segoe UI", 9, "bold"), cursor="hand2", command=self._view_history).pack(side=tk.LEFT, padx=4)
        tk.Button(act, text="Advance Status", bg=COLORS["success"], fg="#fff", bd=0, padx=12, pady=4,
                  font=("Segoe UI", 9, "bold"), cursor="hand2", command=self._advance_status).pack(side=tk.LEFT, padx=4)
        tk.Button(act, text="Assign Staff", bg=COLORS["warning"], fg="#fff", bd=0, padx=12, pady=4,
                  font=("Segoe UI", 9, "bold"), cursor="hand2", command=self._quick_assign).pack(side=tk.LEFT, padx=4)

        self._load_request_table(self.app.requests)

    def _load_request_table(self, data: List[Request]) -> None:
        self.req_tree.delete(*self.req_tree.get_children())
        for r in data:
            self.req_tree.insert("", "end", values=(
                r.request_id, r.student_id, r.category, r.building,
                r.priority, r.status, r.submitted_at, r.assigned_staff_id or "—",
            ))

    def _filter_requests(self) -> None:
        q = self.req_search_var.get().strip()
        results = self.app.search_requests(
            request_id=q, student_id=q,
            category=self.req_cat_var.get(),
            status=self.req_status_var.get(),
        )
        self._load_request_table(results)

    def _selected_request_id(self) -> Optional[str]:
        sel = self.req_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a request first.")
            return None
        return self.req_tree.item(sel[0])["values"][0]

    def _on_request_double(self, _event: Any) -> None:
        self._view_history()

    def _view_history(self) -> None:
        rid = self._selected_request_id()
        if not rid:
            return
        req = self.app.get_request(rid)
        if not req:
            return
        win = tk.Toplevel(self.root)
        win.title(f"History — {rid}")
        win.geometry("520x360")
        win.configure(bg=COLORS["workspace_bg"])
        self._themed_label(win, text=f"Request {rid} History", font=("Segoe UI", 13, "bold")).pack(pady=10)
        txt = self._themed_text(win, height=16)
        txt.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)
        for h in req.history:
            txt.insert(tk.END, f"[{h.timestamp}] {h.status}\n  {h.details} (by {h.actor})\n\n")
        txt.config(state=tk.DISABLED)

    def _advance_status(self) -> None:
        rid = self._selected_request_id()
        if not rid:
            return
        req = self.app.get_request(rid)
        if not req:
            return
        next_map = {
            "Created": "Assigned",
            "Assigned": "In Progress",
            "In Progress": "Resolved",
            "Resolved": "Closed",
        }
        nxt = next_map.get(req.status)
        if not nxt:
            messagebox.showinfo("Done", "No further transition possible.")
            return
        ok, msg = self.app.transition_status(rid, nxt, details=f"Advanced to {nxt}")
        messagebox.showinfo("Status", msg if ok else msg)
        self._refresh_current()

    def _quick_assign(self) -> None:
        rid = self._selected_request_id()
        if not rid:
            return
        req = self.app.get_request(rid)
        if not req:
            return
        recs = self.app.recommend_staff(req)
        if not recs:
            messagebox.showwarning("No Staff", "No suitable available staff found.")
            return
        staff = recs[0][0]
        ok, msg = self.app.assign_staff(rid, staff.staff_id)
        messagebox.showinfo("Assign", msg)
        self._refresh_current()

    # ------------------------------------------------------------------
    # SUBMIT REQUEST
    # ------------------------------------------------------------------
    def _build_submit(self) -> None:
        parent = self.content_frame
        card = self._card(parent, "New Campus Request")

        form = tk.Frame(card, bg=COLORS["card_bg"])
        form.pack(fill=tk.X, padx=20, pady=10)

        fields = [
            ("Request ID (auto if blank)", "rid"),
            ("Student / Faculty ID *", "sid"),
            ("Category *", "cat"),
            ("Building *", "building"),
            ("Room *", "room"),
            ("Description *", "desc"),
            ("Urgency *", "urgency"),
            ("Severity *", "severity"),
            ("People Affected *", "people"),
        ]
        self.submit_vars: Dict[str, tk.Variable] = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(form, text=label, font=("Segoe UI", 9), bg=COLORS["card_bg"],
                     fg=COLORS["text_secondary"]).grid(row=i, column=0, sticky="w", pady=4)
            if key == "cat":
                var = tk.StringVar(value=CATEGORIES[0])
                ttk.Combobox(form, textvariable=var, values=CATEGORIES, width=40, state="readonly").grid(
                    row=i, column=1, sticky="w", pady=4, padx=8)
            elif key == "urgency":
                var = tk.StringVar(value=URGENCY_LEVELS[0])
                ttk.Combobox(form, textvariable=var, values=URGENCY_LEVELS, width=40, state="readonly").grid(
                    row=i, column=1, sticky="w", pady=4, padx=8)
            elif key == "severity":
                var = tk.StringVar(value=SEVERITY_LEVELS[0])
                ttk.Combobox(form, textvariable=var, values=SEVERITY_LEVELS, width=40, state="readonly").grid(
                    row=i, column=1, sticky="w", pady=4, padx=8)
            elif key == "building":
                var = tk.StringVar()
                locs = self.app.graph.vertices()
                ttk.Combobox(form, textvariable=var, values=locs, width=40).grid(
                    row=i, column=1, sticky="w", pady=4, padx=8)
            elif key == "desc":
                var = tk.StringVar()
                self._themed_entry(form, textvariable=var, width=43).grid(
                    row=i, column=1, sticky="w", pady=4, padx=8)
            else:
                var = tk.StringVar()
                if key == "rid":
                    var.set(self.app.next_request_id())
                self._themed_entry(form, textvariable=var, width=43).grid(
                    row=i, column=1, sticky="w", pady=4, padx=8)
            self.submit_vars[key] = var

        # Priority preview
        prev = tk.Label(card, text="", font=("Segoe UI", 10, "bold"),
                        bg=COLORS["card_bg"], fg=COLORS["text_primary"])
        prev.pack(anchor="w", padx=20, pady=4)

        def update_preview(*_):
            try:
                people = int(self.submit_vars["people"].get() or 1)
            except ValueError:
                people = 1
            p, s, em = calculate_priority(
                self.submit_vars["urgency"].get(),
                self.submit_vars["severity"].get(),
                people,
            )
            prev.config(text=f"Calculated Priority: {p}  (score {s})" + ("  [EMERGENCY]" if em else ""),
                        fg=self._priority_color(p))

        for k in ("urgency", "severity", "people"):
            self.submit_vars[k].trace_add("write", update_preview)
        update_preview()

        tk.Button(card, text="Submit Request", bg=COLORS["accent"], fg="#fff", bd=0,
                  font=("Segoe UI", 11, "bold"), padx=20, pady=8, cursor="hand2",
                  command=self._do_submit).pack(anchor="w", padx=20, pady=(8, 20))

    def _do_submit(self) -> None:
        v = self.submit_vars
        try:
            people = int(v["people"].get())
        except ValueError:
            messagebox.showerror("Validation", "People affected must be an integer.")
            return
        ok, msg, req = self.app.submit_request(
            student_id=v["sid"].get().strip(),
            category=v["cat"].get(),
            building=v["building"].get().strip(),
            room=v["room"].get().strip(),
            description=v["desc"].get().strip(),
            urgency=v["urgency"].get(),
            severity=v["severity"].get(),
            people_affected=people,
            request_id=v["rid"].get().strip() or None,
        )
        if ok:
            messagebox.showinfo("Success", msg + f"\nID: {req.request_id}\nPriority: {req.priority}")
            self._show_page("dashboard")
        else:
            messagebox.showerror("Error", msg)

    # ------------------------------------------------------------------
    # PRIORITY QUEUE
    # ------------------------------------------------------------------
    def _build_priority(self) -> None:
        parent = self.content_frame
        self._section_title(parent, "Emergency Requests (processed first)")
        em_card = self._card(parent)
        emergencies = [r for r in self.app.requests if r.is_emergency and r.status in ("Created", "Assigned")]
        if emergencies:
            for r in emergencies:
                tk.Label(em_card, text=f"🚨 {r.request_id} | {r.building} | {r.description[:50]} | Score {r.priority_score}",
                         font=("Segoe UI", 10), bg=COLORS["card_bg"], fg=COLORS["critical"]).pack(anchor="w", padx=12, pady=3)
        else:
            tk.Label(em_card, text="No pending emergency requests.", bg=COLORS["card_bg"],
                     fg=COLORS["text_secondary"]).pack(padx=12, pady=12)

        self._section_title(parent, "Priority Queue (Non-Emergency)")
        heap_card = self._card(parent)
        items = self.app.priority_heap.to_list()
        items_sorted = sorted(items, key=lambda x: (-x[0], x[1]))
        if items_sorted:
            for score, tie, rid in items_sorted[:15]:
                req = self.app.get_request(rid)
                if req and req.status in ("Created", "Assigned"):
                    tk.Label(heap_card, text=f"{rid}  score={score}  priority={req.priority}  {req.building}",
                             font=("Segoe UI", 9), bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=2)
        else:
            tk.Label(heap_card, text="No requests in priority queue.", bg=COLORS["card_bg"],
                     fg=COLORS["text_secondary"]).pack(padx=12, pady=12)

        self._section_title(parent, "Standard Request Queue")
        q_card = self._card(parent)
        qlist = self.app.normal_queue.to_list()
        if qlist:
            tk.Label(q_card, text=" → ".join(qlist[:20]), font=("Segoe UI", 9),
                     bg=COLORS["card_bg"], fg=COLORS["text_primary"], wraplength=900).pack(anchor="w", padx=12, pady=8)
        else:
            tk.Label(q_card, text="Queue is empty.", bg=COLORS["card_bg"],
                     fg=COLORS["text_secondary"]).pack(padx=12, pady=12)

        tk.Button(parent, text="Process Next Request", bg=COLORS["accent"], fg="#fff", bd=0,
                  font=("Segoe UI", 10, "bold"), padx=16, pady=6, cursor="hand2",
                  command=self._process_next).pack(anchor="w", padx=20, pady=12)

    def _process_next(self) -> None:
        req = self.app.get_next_to_process()
        if not req:
            messagebox.showinfo("Queue", "No pending requests to process.")
            return
        if req.status == "Created":
            recs = self.app.recommend_staff(req)
            if recs:
                self.app.assign_staff(req.request_id, recs[0][0].staff_id)
        ok, msg = self.app.transition_status(req.request_id, "In Progress", details="Picked from priority processing")
        messagebox.showinfo("Processed", f"{req.request_id} → In Progress\n{msg}")
        self._refresh_current()

    # ------------------------------------------------------------------
    # STAFF & ASSIGNMENTS
    # ------------------------------------------------------------------
    def _build_staff(self) -> None:
        parent = self.content_frame
        table_frame = tk.Frame(parent, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                               highlightthickness=1)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        cols = ("ID", "Name", "Skills", "Location", "Available", "Active", "Completed")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120)
        tree.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        for s in self.app.staff:
            tree.insert("", "end", values=(
                s.staff_id, s.name, ", ".join(s.skills[:3]), s.location,
                "Yes" if s.available else "No", s.active_tasks, s.completed_tasks,
            ))

        # Assignment panel
        self._section_title(parent, "Assign Staff to Request")
        asg = tk.Frame(parent, bg=COLORS["workspace_bg"])
        asg.pack(fill=tk.X, padx=16, pady=4)
        self._themed_label(asg, text="Request ID:").pack(side=tk.LEFT)
        rid_var = tk.StringVar()
        self._themed_entry(asg, textvariable=rid_var, width=14).pack(side=tk.LEFT, padx=4)
        self._themed_label(asg, text="Staff ID:").pack(side=tk.LEFT, padx=(12, 0))
        sid_var = tk.StringVar()
        self._themed_entry(asg, textvariable=sid_var, width=12).pack(side=tk.LEFT, padx=4)

        def do_assign():
            ok, msg = self.app.assign_staff(rid_var.get().strip(), sid_var.get().strip())
            messagebox.showinfo("Assign", msg)
            if ok:
                self._refresh_current()

        def do_recommend():
            req = self.app.get_request(rid_var.get().strip())
            if not req:
                messagebox.showerror("Error", "Request not found")
                return
            recs = self.app.recommend_staff(req)
            if not recs:
                messagebox.showinfo("Recommend", "No suitable staff.")
                return
            lines = [f"{s.staff_id} {s.name} (score {sc:.0f}, tasks={s.active_tasks})" for s, sc in recs[:5]]
            messagebox.showinfo("Recommendations", "\n".join(lines))

        tk.Button(asg, text="Assign", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=do_assign).pack(side=tk.LEFT, padx=8)
        tk.Button(asg, text="Recommend Best", bg=COLORS["success"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=do_recommend).pack(side=tk.LEFT, padx=4)

    # ------------------------------------------------------------------
    # SLA MONITORING
    # ------------------------------------------------------------------
    def _build_sla(self) -> None:
        parent = self.content_frame
        m = self.app.dashboard_metrics()
        self._section_title(parent, f"Overdue Requests ({m['overdue']})")
        card = self._card(parent)
        overdue = m["overdue_list"]
        if overdue:
            cols = ("ID", "Priority", "Deadline", "Status", "Building")
            tree = ttk.Treeview(card, columns=cols, show="headings", height=8)
            for c in cols:
                tree.heading(c, text=c)
                tree.column(c, width=120)
            tree.pack(fill=tk.X, padx=8, pady=8)
            for r in overdue:
                tree.insert("", "end", values=(r.request_id, r.priority, r.deadline, r.status, r.building))
        else:
            tk.Label(card, text="No overdue requests. Great job!", bg=COLORS["card_bg"],
                     fg=COLORS["success"], font=("Segoe UI", 11)).pack(padx=12, pady=20)

        self._section_title(parent, "All Active Deadlines")
        card2 = self._card(parent)
        cols = ("ID", "Priority", "Submitted", "Deadline", "Status", "Overdue?")
        tree2 = ttk.Treeview(card2, columns=cols, show="headings", height=10)
        for c in cols:
            tree2.heading(c, text=c)
            tree2.column(c, width=110)
        tree2.pack(fill=tk.X, padx=8, pady=8)
        for r in self.app.requests:
            if r.status in ("Resolved", "Closed"):
                continue
            tree2.insert("", "end", values=(
                r.request_id, r.priority, r.submitted_at, r.deadline or "—",
                r.status, "YES" if is_overdue(r) else "No",
            ))

        info = self._card(parent, "SLA Rules")
        tk.Label(info, text="Critical: 2 hours  |  High: 8 hours  |  Medium: 48 hours  |  Low: 72 hours",
                 font=("Segoe UI", 10), bg=COLORS["card_bg"], fg=COLORS["text_secondary"]).pack(padx=12, pady=8)

    # ------------------------------------------------------------------
    # RESOURCES
    # ------------------------------------------------------------------
    def _build_resources(self) -> None:
        parent = self.content_frame
        table_frame = tk.Frame(parent, bg=COLORS["card_bg"], highlightbackground=COLORS["card_border"],
                               highlightthickness=1)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        cols = ("ID", "Name", "Total", "Available", "Assigned")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=130)
        tree.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        for r in self.app.resources:
            tree.insert("", "end", values=(r.resource_id, r.name, r.total, r.available, r.assigned))

        act = tk.Frame(parent, bg=COLORS["workspace_bg"])
        act.pack(fill=tk.X, padx=16, pady=8)
        self._themed_label(act, text="Resource ID:").pack(side=tk.LEFT)
        rid_v = tk.StringVar()
        self._themed_entry(act, textvariable=rid_v, width=14).pack(side=tk.LEFT, padx=4)
        self._themed_label(act, text="Qty:").pack(side=tk.LEFT, padx=(8, 0))
        qty_v = tk.StringVar(value="1")
        self._themed_entry(act, textvariable=qty_v, width=6).pack(side=tk.LEFT, padx=4)

        def alloc():
            try:
                q = int(qty_v.get())
            except ValueError:
                messagebox.showerror("Error", "Qty must be integer")
                return
            ok, msg = self.app.allocate_resource(rid_v.get().strip(), q)
            messagebox.showinfo("Allocate", msg)
            if ok:
                self._refresh_current()

        def rel():
            try:
                q = int(qty_v.get())
            except ValueError:
                messagebox.showerror("Error", "Qty must be integer")
                return
            ok, msg = self.app.release_resource(rid_v.get().strip(), q)
            messagebox.showinfo("Release", msg)
            if ok:
                self._refresh_current()

        tk.Button(act, text="Allocate", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=alloc).pack(side=tk.LEFT, padx=8)
        tk.Button(act, text="Release", bg=COLORS["warning"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=rel).pack(side=tk.LEFT, padx=4)

    # ------------------------------------------------------------------
    # CAMPUS MAP & ROUTING
    # ------------------------------------------------------------------
    def _build_map(self) -> None:
        parent = self.content_frame
        self._section_title(parent, "Campus Locations")
        locs = self.app.graph.vertices()
        card = self._card(parent)
        tk.Label(card, text=", ".join(locs), font=("Segoe UI", 9), bg=COLORS["card_bg"],
                 fg=COLORS["text_primary"], wraplength=900, justify="left").pack(anchor="w", padx=12, pady=8)

        self._section_title(parent, "Shortest Path (Dijkstra)")
        form = tk.Frame(parent, bg=COLORS["workspace_bg"])
        form.pack(fill=tk.X, padx=16, pady=4)
        self._themed_label(form, text="From:").pack(side=tk.LEFT)
        from_v = tk.StringVar(value=locs[0] if locs else "")
        ttk.Combobox(form, textvariable=from_v, values=locs, width=18, state="readonly").pack(side=tk.LEFT, padx=4)
        self._themed_label(form, text="To:").pack(side=tk.LEFT, padx=(12, 0))
        to_v = tk.StringVar(value=locs[1] if len(locs) > 1 else "")
        ttk.Combobox(form, textvariable=to_v, values=locs, width=18, state="readonly").pack(side=tk.LEFT, padx=4)

        result_lbl = self._themed_label(parent, text="", wraplength=900, justify="left")
        result_lbl.pack(anchor="w", padx=20, pady=8)

        def find_path():
            dist, path = self.app.shortest_path(from_v.get(), to_v.get())
            if dist is None:
                result_lbl.config(text="No path found (locations disconnected or invalid).", fg=COLORS["danger"])
            else:
                result_lbl.config(text=f"Distance: {dist:.0f} m\nRoute: {' → '.join(path)}", fg=COLORS["success"])

        tk.Button(form, text="Find Shortest Path", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=find_path).pack(side=tk.LEFT, padx=12)

        # Add edge
        self._section_title(parent, "Extend Graph")
        addf = tk.Frame(parent, bg=COLORS["workspace_bg"])
        addf.pack(fill=tk.X, padx=16, pady=4)
        self._themed_label(addf, text="Location A:").pack(side=tk.LEFT)
        a_v = tk.StringVar()
        self._themed_entry(addf, textvariable=a_v, width=16).pack(side=tk.LEFT, padx=4)
        self._themed_label(addf, text="Location B:").pack(side=tk.LEFT, padx=(8, 0))
        b_v = tk.StringVar()
        self._themed_entry(addf, textvariable=b_v, width=16).pack(side=tk.LEFT, padx=4)
        self._themed_label(addf, text="Weight (m):").pack(side=tk.LEFT, padx=(8, 0))
        w_v = tk.StringVar(value="100")
        self._themed_entry(addf, textvariable=w_v, width=8).pack(side=tk.LEFT, padx=4)

        def add_edge():
            try:
                w = float(w_v.get())
            except ValueError:
                messagebox.showerror("Error", "Weight must be a number")
                return
            try:
                self.app.graph.add_edge(a_v.get().strip(), b_v.get().strip(), w)
                self.app._save_graph()
                messagebox.showinfo("Graph", "Edge added and saved.")
                self._refresh_current()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(addf, text="Add Edge", bg=COLORS["success"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=add_edge).pack(side=tk.LEFT, padx=8)

        # Edges list
        self._section_title(parent, "Current Edges")
        ecard = self._card(parent)
        for u, v, w in self.app.graph.edges()[:25]:
            tk.Label(ecard, text=f"{u} ↔ {v}  ({w:.0f} m)", font=("Segoe UI", 9),
                     bg=COLORS["card_bg"], fg=COLORS["text_secondary"]).pack(anchor="w", padx=12, pady=1)

    # ------------------------------------------------------------------
    # BST EXPLORER
    # ------------------------------------------------------------------
    def _build_bst(self) -> None:
        parent = self.content_frame
        self._section_title(parent, "Request Index Explorer")
        info = self._card(parent)
        tk.Label(info, text=f"Indexed Requests: {self.app.bst.size()}",
                 font=("Segoe UI", 11), bg=COLORS["card_bg"], fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=8)

        # Search
        sf = tk.Frame(parent, bg=COLORS["workspace_bg"])
        sf.pack(fill=tk.X, padx=16, pady=4)
        self._themed_label(sf, text="Search Request ID:").pack(side=tk.LEFT)
        sk = tk.StringVar()
        self._themed_entry(sf, textvariable=sk, width=16).pack(side=tk.LEFT, padx=4)
        res_lbl = self._themed_label(parent, text="")
        res_lbl.pack(anchor="w", padx=20)

        def do_search():
            val = self.app.bst.search(sk.get().strip())
            if val:
                res_lbl.config(text=f"Found: {val.request_id} | {val.status} | {val.priority} | {val.building}",
                               fg=COLORS["success"])
            else:
                res_lbl.config(text="Request not found in index.", fg=COLORS["danger"])

        tk.Button(sf, text="Search", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=3,
                  cursor="hand2", command=do_search).pack(side=tk.LEFT, padx=8)

        # Browse orders
        self._section_title(parent, "Browse Requests by Order")
        trav_frame = tk.Frame(parent, bg=COLORS["workspace_bg"])
        trav_frame.pack(fill=tk.X, padx=16, pady=4)

        out = tk.Text(parent, height=12, font=("Consolas", 9), wrap=tk.WORD,
                      bg=COLORS["card_bg"], fg=COLORS["text_primary"],
                      insertbackground=COLORS["text_primary"])
        out.pack(fill=tk.BOTH, expand=True, padx=16, pady=8)

        def show_trav(kind: str):
            out.delete("1.0", tk.END)
            if kind == "in":
                data = self.app.bst.inorder()
                out.insert(tk.END, "Sorted by Request ID:\n\n")
            elif kind == "pre":
                data = self.app.bst.preorder()
                out.insert(tk.END, "Root-first order:\n\n")
            else:
                data = self.app.bst.postorder()
                out.insert(tk.END, "Children-first order:\n\n")
            if not data:
                out.insert(tk.END, "(no requests indexed)")
            else:
                for k, v in data:
                    out.insert(tk.END, f"{k}  [{v.status}]  {v.priority}\n")

        tk.Button(trav_frame, text="Sorted View", bg=COLORS["accent"], fg="#fff", bd=0, padx=12, pady=4,
                  cursor="hand2", command=lambda: show_trav("in")).pack(side=tk.LEFT, padx=4)
        tk.Button(trav_frame, text="Root-First", bg=COLORS["sidebar_bg"], fg="#fff", bd=0, padx=12, pady=4,
                  cursor="hand2", command=lambda: show_trav("pre")).pack(side=tk.LEFT, padx=4)
        tk.Button(trav_frame, text="Children-First", bg=COLORS["sidebar_bg"], fg="#fff", bd=0, padx=12, pady=4,
                  cursor="hand2", command=lambda: show_trav("post")).pack(side=tk.LEFT, padx=4)

    # ------------------------------------------------------------------
    # DSA PERFORMANCE LAB
    # ------------------------------------------------------------------
    def _build_lab(self) -> None:
        parent = self.content_frame
        self._section_title(parent, "Performance Comparison Lab")
        info = self._card(parent)
        tk.Label(info, text="Compare search speed (Linear vs Instant Lookup) and sorting speed (Quick vs Merge).\n"
                            "Same datasets used for fair comparison. Median of 5 timed runs.",
                 font=("Segoe UI", 9), bg=COLORS["card_bg"], fg=COLORS["text_secondary"],
                 justify="left").pack(anchor="w", padx=12, pady=8)

        ctrl = tk.Frame(parent, bg=COLORS["workspace_bg"])
        ctrl.pack(fill=tk.X, padx=16, pady=8)
        tk.Button(ctrl, text="Run Benchmarks", bg=COLORS["accent"], fg="#fff", bd=0,
                  font=("Segoe UI", 11, "bold"), padx=20, pady=8, cursor="hand2",
                  command=lambda: self._run_benchmarks(out)).pack(side=tk.LEFT)

        out = self._themed_text(parent, height=22)
        out.pack(fill=tk.BOTH, expand=True, padx=16, pady=8)
        out.insert(tk.END, "Click 'Run Benchmarks' to start.\n\n"
                           "What is compared:\n"
                           "  Linear Search  — checks each record one by one\n"
                           "  Instant Lookup — direct key-based retrieval\n"
                           "  Quick Sort     — fast average-case sorting\n"
                           "  Merge Sort     — consistent predictable sorting\n\n"
                           "Timings vary with hardware and system load.")

    def _run_benchmarks(self, out: tk.Text) -> None:
        out.delete("1.0", tk.END)
        out.insert(tk.END, "Running benchmarks… please wait.\n\n")
        out.update()

        sizes = [100, 500, 1000, 5000]
        results_search = []
        results_sort = []

        for n in sizes:
            # Generate dataset
            ids = [f"REQ-{10000 + i}" for i in range(n)]
            random.shuffle(ids)
            target = ids[n // 2]

            # Hash table
            ht = HashTable(capacity=max(16, n // 2))
            for i, rid in enumerate(ids):
                ht.put(rid, i)

            # Linear search times
            lin_times = []
            for _ in range(5):
                t0 = time.perf_counter()
                linear_search(ids, target)
                lin_times.append(time.perf_counter() - t0)
            lin_med = sorted(lin_times)[2]

            # Hash lookup times
            hash_times = []
            for _ in range(5):
                t0 = time.perf_counter()
                ht.get(target)
                hash_times.append(time.perf_counter() - t0)
            hash_med = sorted(hash_times)[2]

            results_search.append((n, lin_med * 1000, hash_med * 1000))

            # Sorting data
            data = list(range(n))
            random.shuffle(data)

            qs_times = []
            for _ in range(5):
                arr = list(data)
                t0 = time.perf_counter()
                quick_sort(arr)
                qs_times.append(time.perf_counter() - t0)
            qs_med = sorted(qs_times)[2]

            ms_times = []
            for _ in range(5):
                arr = list(data)
                t0 = time.perf_counter()
                merge_sort(arr)
                ms_times.append(time.perf_counter() - t0)
            ms_med = sorted(ms_times)[2]

            results_sort.append((n, qs_med * 1000, ms_med * 1000))

        out.insert(tk.END, "=== SEARCH: Linear vs Instant Lookup (median ms) ===\n")
        out.insert(tk.END, f"{'N':>8}  {'Linear (ms)':>14}  {'Instant (ms)':>12}  Speedup\n")
        out.insert(tk.END, "-" * 55 + "\n")
        for n, lin, hsh in results_search:
            speed = lin / hsh if hsh > 0 else float("inf")
            out.insert(tk.END, f"{n:>8}  {lin:>14.4f}  {hsh:>12.4f}  {speed:>7.1f}x\n")

        out.insert(tk.END, "\n=== SORT: Quick vs Merge (median ms) ===\n")
        out.insert(tk.END, f"{'N':>8}  {'Quick Sort (ms)':>16}  {'Merge Sort (ms)':>16}\n")
        out.insert(tk.END, "-" * 50 + "\n")
        for n, qs, ms in results_sort:
            out.insert(tk.END, f"{n:>8}  {qs:>16.4f}  {ms:>16.4f}\n")

        out.insert(tk.END, "\nNote: Instant lookup is much faster for large datasets.\n"
                           "Merge Sort stays predictable; Quick Sort is often faster in practice.\n")
        out.see(tk.END)
