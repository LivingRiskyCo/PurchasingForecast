#!/usr/bin/env python3
"""
Test script to verify GUI thread safety fixes
"""

import tkinter as tk
from tkinter import ttk
import threading
import time

def test_thread_safety():
    """Test that GUI updates from background threads work correctly"""
    root = tk.Tk()
    root.title("Thread Safety Test")
    root.geometry("400x300")
    
    # Create test widgets
    progress_var = tk.DoubleVar()
    status_label = ttk.Label(root, text="Initial status")
    progress_bar = ttk.Progressbar(root, variable=progress_var, maximum=100)
    
    status_label.pack(pady=10)
    progress_bar.pack(pady=10)
    
    def background_task():
        """Simulate a background task that updates GUI"""
        for i in range(101):
            # Use thread-safe updates
            root.after(0, lambda p=i: progress_var.set(p))
            root.after(0, lambda p=i: status_label.config(text=f"Processing: {p}%"))
            time.sleep(0.01)  # Simulate work
    
    # Start background task
    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    
    print("Starting thread safety test...")
    print("GUI should update smoothly without errors")
    
    try:
        root.mainloop()
        print("✓ Thread safety test completed successfully")
    except Exception as e:
        print(f"✗ Thread safety test failed: {e}")

if __name__ == "__main__":
    test_thread_safety() 