#!/usr/bin/env python3
"""
Parts List Manager
A tool for managing multiple parts lists with duplicate detection and special considerations.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple

class PartItem:
    """Represents a single part with its quantity"""
    def __init__(self, part_number: str, quantity: int):
        self.part_number = part_number
        self.quantity = quantity
        self.date_added = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        return {
            'part_number': self.part_number,
            'quantity': self.quantity,
            'date_added': self.date_added
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PartItem':
        item = cls(data['part_number'], data['quantity'])
        item.date_added = data.get('date_added', datetime.now().isoformat())
        return item

class PartsList:
    """Represents a single parts list with title and status"""
    def __init__(self, title: str):
        self.title = title
        self.parts: Dict[str, PartItem] = {}
        self.status = "open"  # "open" or "closed"
        self.date_created = datetime.now().isoformat()
        self.date_closed = None
    
    def add_part(self, part_number: str, quantity: int) -> bool:
        """Add a part to the list. Returns False if part already exists."""
        if part_number in self.parts:
            return False
        self.parts[part_number] = PartItem(part_number, quantity)
        return True
    
    def update_part_quantity(self, part_number: str, quantity: int) -> bool:
        """Update quantity of existing part. Returns False if part doesn't exist."""
        if part_number not in self.parts:
            return False
        self.parts[part_number].quantity = quantity
        return True
    
    def remove_part(self, part_number: str) -> bool:
        """Remove a part from the list. Returns False if part doesn't exist."""
        if part_number not in self.parts:
            return False
        del self.parts[part_number]
        return True
    
    def close_list(self):
        """Mark the list as closed"""
        self.status = "closed"
        self.date_closed = datetime.now().isoformat()
    
    def reopen_list(self):
        """Mark the list as open"""
        self.status = "open"
        self.date_closed = None
    
    def to_dict(self) -> dict:
        return {
            'title': self.title,
            'parts': {pn: part.to_dict() for pn, part in self.parts.items()},
            'status': self.status,
            'date_created': self.date_created,
            'date_closed': self.date_closed
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PartsList':
        parts_list = cls(data['title'])
        parts_list.status = data.get('status', 'open')
        parts_list.date_created = data.get('date_created', datetime.now().isoformat())
        parts_list.date_closed = data.get('date_closed')
        
        for part_data in data.get('parts', {}).values():
            part = PartItem.from_dict(part_data)
            parts_list.parts[part.part_number] = part
        
        return parts_list

class SpecialConsiderations:
    """Manages special considerations for part numbers"""
    def __init__(self):
        self.considerations: Dict[str, str] = {}
    
    def add_consideration(self, part_number: str, note: str):
        """Add or update a special consideration for a part number"""
        self.considerations[part_number] = note
    
    def get_consideration(self, part_number: str) -> Optional[str]:
        """Get special consideration for a part number"""
        return self.considerations.get(part_number)
    
    def remove_consideration(self, part_number: str) -> bool:
        """Remove special consideration for a part number"""
        if part_number not in self.considerations:
            return False
        del self.considerations[part_number]
        return True
    
    def to_dict(self) -> dict:
        return {'considerations': self.considerations}
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SpecialConsiderations':
        sc = cls()
        sc.considerations = data.get('considerations', {})
        return sc

class PartsManager:
    """Main application class for managing parts lists"""
    def __init__(self):
        self.lists: Dict[str, PartsList] = {}
        self.special_considerations = SpecialConsiderations()
        self.data_file = "/workspace/parts_data.json"
        self.load_data()
    
    def create_list(self, title: str) -> bool:
        """Create a new parts list. Returns False if title already exists."""
        if title in self.lists:
            return False
        self.lists[title] = PartsList(title)
        return True
    
    def find_part_in_other_lists(self, part_number: str, exclude_list: str = None) -> List[str]:
        """Find which lists contain a specific part number"""
        found_in = []
        for list_title, parts_list in self.lists.items():
            if exclude_list and list_title == exclude_list:
                continue
            if part_number in parts_list.parts:
                found_in.append(list_title)
        return found_in
    
    def save_data(self):
        """Save all data to JSON file"""
        data = {
            'lists': {title: parts_list.to_dict() for title, parts_list in self.lists.items()},
            'special_considerations': self.special_considerations.to_dict()
        }
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save data: {str(e)}")
    
    def load_data(self):
        """Load data from JSON file"""
        if not os.path.exists(self.data_file):
            return
        
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
            
            # Load lists
            for title, list_data in data.get('lists', {}).items():
                self.lists[title] = PartsList.from_dict(list_data)
            
            # Load special considerations
            self.special_considerations = SpecialConsiderations.from_dict(
                data.get('special_considerations', {})
            )
        except Exception as e:
            messagebox.showerror("Load Error", f"Failed to load data: {str(e)}")

class PartsManagerGUI:
    """GUI for the Parts Manager application"""
    def __init__(self):
        self.manager = PartsManager()
        self.root = tk.Tk()
        self.root.title("Parts List Manager")
        self.root.geometry("1000x700")
        
        # Current active list
        self.current_list = None
        
        self.setup_gui()
        self.refresh_lists()
    
    def setup_gui(self):
        """Set up the main GUI components"""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top frame for controls
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Lists management frame
        lists_frame = ttk.LabelFrame(top_frame, text="Lists Management")
        lists_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        ttk.Button(lists_frame, text="New List", command=self.create_new_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(lists_frame, text="Close List", command=self.close_current_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(lists_frame, text="Reopen List", command=self.reopen_current_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(lists_frame, text="Delete List", command=self.delete_current_list).pack(side=tk.LEFT, padx=5)
        
        # Special considerations frame
        considerations_frame = ttk.LabelFrame(top_frame, text="Special Considerations")
        considerations_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        ttk.Button(considerations_frame, text="Manage", command=self.manage_special_considerations).pack(padx=5)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
    def create_new_list(self):
        """Create a new parts list"""
        title = simpledialog.askstring("New List", "Enter list title:")
        if not title:
            return
        
        if not self.manager.create_list(title):
            messagebox.showerror("Error", "A list with this title already exists!")
            return
        
        self.manager.save_data()
        self.refresh_lists()
        
        # Switch to the new list
        for i in range(self.notebook.index("end")):
            if self.notebook.tab(i, "text").startswith(title):
                self.notebook.select(i)
                break
    
    def close_current_list(self):
        """Close the current list"""
        if not self.current_list:
            messagebox.showwarning("Warning", "No list selected!")
            return
        
        if self.manager.lists[self.current_list].status == "closed":
            messagebox.showinfo("Info", "List is already closed!")
            return
        
        result = messagebox.askyesno("Confirm", f"Close list '{self.current_list}'?")
        if result:
            self.manager.lists[self.current_list].close_list()
            self.manager.save_data()
            self.refresh_lists()
    
    def reopen_current_list(self):
        """Reopen the current list"""
        if not self.current_list:
            messagebox.showwarning("Warning", "No list selected!")
            return
        
        if self.manager.lists[self.current_list].status == "open":
            messagebox.showinfo("Info", "List is already open!")
            return
        
        result = messagebox.askyesno("Confirm", f"Reopen list '{self.current_list}'?")
        if result:
            self.manager.lists[self.current_list].reopen_list()
            self.manager.save_data()
            self.refresh_lists()
    
    def delete_current_list(self):
        """Delete the current list"""
        if not self.current_list:
            messagebox.showwarning("Warning", "No list selected!")
            return
        
        result = messagebox.askyesno("Confirm", f"Delete list '{self.current_list}'? This cannot be undone!")
        if result:
            del self.manager.lists[self.current_list]
            self.manager.save_data()
            self.refresh_lists()
    
    def on_tab_changed(self, event):
        """Handle tab selection change"""
        try:
            current_tab = self.notebook.index(self.notebook.select())
            tab_text = self.notebook.tab(current_tab, "text")
            # Extract list name from tab text (remove status indicators)
            self.current_list = tab_text.split(" (")[0] if " (" in tab_text else tab_text
        except:
            self.current_list = None
    
    def refresh_lists(self):
        """Refresh the notebook tabs with current lists"""
        # Clear all tabs
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        
        # Add tabs for each list
        for title, parts_list in self.manager.lists.items():
            status_indicator = "🔒" if parts_list.status == "closed" else "📝"
            tab_title = f"{title} ({status_indicator})"
            
            # Create frame for this list
            list_frame = self.create_list_frame(parts_list)
            self.notebook.add(list_frame, text=tab_title)
        
        # Set current list if there are any lists
        if self.manager.lists:
            self.current_list = list(self.manager.lists.keys())[0]
    
    def create_list_frame(self, parts_list: PartsList) -> ttk.Frame:
        """Create a frame for displaying and managing a parts list"""
        frame = ttk.Frame(self.notebook)
        
        # Top section for adding parts
        add_frame = ttk.LabelFrame(frame, text="Add Part")
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Part number entry
        ttk.Label(add_frame, text="Part Number:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        part_entry = ttk.Entry(add_frame, width=20)
        part_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Quantity entry
        ttk.Label(add_frame, text="Quantity:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        qty_entry = ttk.Entry(add_frame, width=10)
        qty_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Add button
        add_btn = ttk.Button(add_frame, text="Add Part", 
                           command=lambda: self.add_part_to_list(parts_list.title, part_entry, qty_entry))
        add_btn.grid(row=0, column=4, padx=10, pady=5)
        
        # Bind Enter key to add part
        def on_enter(event):
            self.add_part_to_list(parts_list.title, part_entry, qty_entry)
        
        part_entry.bind("<Return>", on_enter)
        qty_entry.bind("<Return>", on_enter)
        
        # Parts list display
        list_frame = ttk.LabelFrame(frame, text=f"Parts in '{parts_list.title}' - Status: {parts_list.status.upper()}")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Treeview for parts
        columns = ("Part Number", "Quantity", "Date Added")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Scrollbar for treeview
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate treeview
        for part in parts_list.parts.values():
            tree.insert("", tk.END, values=(part.part_number, part.quantity, part.date_added[:10]))
        
        # Context menu for parts
        def on_right_click(event):
            item = tree.selection()[0] if tree.selection() else None
            if item:
                self.show_part_context_menu(event, parts_list.title, tree.item(item)["values"][0])
        
        tree.bind("<Button-3>", on_right_click)  # Right click
        
        return frame
    
    def add_part_to_list(self, list_title: str, part_entry: ttk.Entry, qty_entry: ttk.Entry):
        """Add a part to the specified list"""
        part_number = part_entry.get().strip().upper()
        quantity_str = qty_entry.get().strip()
        
        if not part_number or not quantity_str:
            messagebox.showwarning("Warning", "Please enter both part number and quantity!")
            return
        
        try:
            quantity = int(quantity_str)
            if quantity <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Quantity must be a positive integer!")
            return
        
        parts_list = self.manager.lists[list_title]
        
        # Check if list is closed
        if parts_list.status == "closed":
            messagebox.showwarning("Warning", "Cannot add parts to a closed list!")
            return
        
        # Check for special considerations
        consideration = self.manager.special_considerations.get_consideration(part_number)
        if consideration:
            messagebox.showinfo("Special Consideration", 
                              f"Part Number: {part_number}\n\nSpecial Consideration:\n{consideration}")
        
        # Check if part already exists in this list
        if part_number in parts_list.parts:
            existing_qty = parts_list.parts[part_number].quantity
            result = messagebox.askyesno("Duplicate Part", 
                                       f"Part '{part_number}' already exists in list '{list_title}' with quantity {existing_qty}.\n\nDo you want to update the quantity to {quantity}?")
            if result:
                parts_list.update_part_quantity(part_number, quantity)
                part_entry.delete(0, tk.END)
                qty_entry.delete(0, tk.END)
                self.manager.save_data()
                self.refresh_lists()
            return
        
        # Check if part exists in other lists
        other_lists = self.manager.find_part_in_other_lists(part_number, list_title)
        if other_lists:
            result = messagebox.askyesno("Part Exists in Other Lists", 
                                       f"Part '{part_number}' already exists in: {', '.join(other_lists)}\n\nDo you want to add it to '{list_title}' anyway?")
            if not result:
                return
        
        # Add the part
        if parts_list.add_part(part_number, quantity):
            part_entry.delete(0, tk.END)
            qty_entry.delete(0, tk.END)
            self.manager.save_data()
            self.refresh_lists()
        else:
            messagebox.showerror("Error", "Failed to add part!")
    
    def show_part_context_menu(self, event, list_title: str, part_number: str):
        """Show context menu for a part"""
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(label="Edit Quantity", 
                               command=lambda: self.edit_part_quantity(list_title, part_number))
        context_menu.add_command(label="Remove Part", 
                               command=lambda: self.remove_part_from_list(list_title, part_number))
        context_menu.add_separator()
        context_menu.add_command(label="Add Special Consideration", 
                               command=lambda: self.add_special_consideration(part_number))
        
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()
    
    def edit_part_quantity(self, list_title: str, part_number: str):
        """Edit the quantity of a part"""
        current_qty = self.manager.lists[list_title].parts[part_number].quantity
        new_qty = simpledialog.askinteger("Edit Quantity", 
                                        f"Enter new quantity for {part_number}:", 
                                        initialvalue=current_qty, minvalue=1)
        if new_qty:
            self.manager.lists[list_title].update_part_quantity(part_number, new_qty)
            self.manager.save_data()
            self.refresh_lists()
    
    def remove_part_from_list(self, list_title: str, part_number: str):
        """Remove a part from a list"""
        result = messagebox.askyesno("Confirm Removal", 
                                   f"Remove part '{part_number}' from list '{list_title}'?")
        if result:
            self.manager.lists[list_title].remove_part(part_number)
            self.manager.save_data()
            self.refresh_lists()
    
    def add_special_consideration(self, part_number: str):
        """Add a special consideration for a part number"""
        current_note = self.manager.special_considerations.get_consideration(part_number) or ""
        note = simpledialog.askstring("Special Consideration", 
                                    f"Enter special consideration for {part_number}:", 
                                    initialvalue=current_note)
        if note is not None:  # User didn't cancel
            if note.strip():
                self.manager.special_considerations.add_consideration(part_number, note.strip())
            else:
                self.manager.special_considerations.remove_consideration(part_number)
            self.manager.save_data()
    
    def manage_special_considerations(self):
        """Open a window to manage all special considerations"""
        # Create a new window
        window = tk.Toplevel(self.root)
        window.title("Manage Special Considerations")
        window.geometry("600x400")
        window.transient(self.root)
        window.grab_set()
        
        # Frame for adding new considerations
        add_frame = ttk.LabelFrame(window, text="Add New Consideration")
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(add_frame, text="Part Number:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        part_entry = ttk.Entry(add_frame, width=20)
        part_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Note:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.NW)
        note_text = tk.Text(add_frame, width=40, height=3)
        note_text.grid(row=1, column=1, padx=5, pady=5)
        
        def add_consideration():
            part = part_entry.get().strip().upper()
            note = note_text.get("1.0", tk.END).strip()
            if part and note:
                self.manager.special_considerations.add_consideration(part, note)
                self.manager.save_data()
                part_entry.delete(0, tk.END)
                note_text.delete("1.0", tk.END)
                refresh_considerations()
        
        ttk.Button(add_frame, text="Add", command=add_consideration).grid(row=1, column=2, padx=5, pady=5, sticky=tk.N)
        
        # Frame for existing considerations
        list_frame = ttk.LabelFrame(window, text="Existing Considerations")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Treeview for considerations
        columns = ("Part Number", "Note")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        tree.heading("Part Number", text="Part Number")
        tree.heading("Note", text="Note")
        tree.column("Part Number", width=150)
        tree.column("Note", width=350)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        def refresh_considerations():
            tree.delete(*tree.get_children())
            for part, note in self.manager.special_considerations.considerations.items():
                tree.insert("", tk.END, values=(part, note))
        
        def on_double_click(event):
            item = tree.selection()[0] if tree.selection() else None
            if item:
                part_number = tree.item(item)["values"][0]
                current_note = self.manager.special_considerations.get_consideration(part_number)
                self.add_special_consideration(part_number)
                refresh_considerations()
        
        tree.bind("<Double-1>", on_double_click)
        
        refresh_considerations()
    
    def run(self):
        """Start the GUI application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        """Handle application closing"""
        self.manager.save_data()
        self.root.destroy()

if __name__ == "__main__":
    app = PartsManagerGUI()
    app.run()