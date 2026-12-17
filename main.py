"""
UniFlowX — Smart Campus Request Management System
Entry point.
"""

import sys
import tkinter as tk
from tkinter import messagebox


def main() -> None:
    try:
        from gui import CampusFlowGUI
    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure you are running from the UniFlowX project directory.")
        sys.exit(1)

    root = tk.Tk()
    try:
        app = CampusFlowGUI(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Startup Error", f"Failed to start UniFlowX:\n{e}")
        raise


if __name__ == "__main__":
    main()
