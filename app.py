import json
import os
import sys
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


APP_TITLE = "Parts List Manager"
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lists_data.json")
DATETIME_FMT = "%Y-%m-%dT%H:%M:%S"


# ------------------------------
# Utility functions
# ------------------------------

def now_iso() -> str:
    return datetime.now().strftime(DATETIME_FMT)


def normalize_part_number(part_number: str) -> str:
    if part_number is None:
        return ""
    return part_number.strip().upper()


# ------------------------------
# Data persistence
# ------------------------------

class DataStore:
    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.data: Dict = {
            "lists": [],
            "special_considerations": {}
        }
        self._load()

    def _load(self) -> None:
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except Exception:
                # If broken, keep defaults but backup file
                try:
                    backup = self.file_path + ".bak"
                    os.replace(self.file_path, backup)
                except Exception:
                    pass
                self.data = {"lists": [], "special_considerations": {}}
        else:
            self._save()

    def _save(self) -> None:
        tmp_path = self.file_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
        os.replace(tmp_path, self.file_path)

    # Public API
    def get_lists(self) -> List[Dict]:
        return self.data.get("lists", [])

    def set_lists(self, lists_: List[Dict]) -> None:
        self.data["lists"] = lists_
        self._save()

    def get_special_notes(self) -> Dict[str, str]:
        return self.data.get("special_considerations", {})

    def set_special_notes(self, notes: Dict[str, str]) -> None:
        self.data["special_considerations"] = notes
        self._save()


# ------------------------------
# Dialogs
# ------------------------------

class RenameDialog(simpledialog.Dialog):
    def __init__(self, parent, initial_title: str):
        self.new_title: Optional[str] = None
        self.initial_title = initial_title
        super().__init__(parent, title="Rename List")

    def body(self, master):
        ttk.Label(master, text="List title:").grid(row=0, column=0, sticky="w", padx=6, pady=6)
        self.entry = ttk.Entry(master, width=40)
        self.entry.grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        self.entry.insert(0, self.initial_title)
        master.columnconfigure(1, weight=1)
        return self.entry

    def apply(self):
        self.new_title = self.entry.get().strip()


class SameListDuplicateDialog(simpledialog.Dialog):
    def __init__(self, parent, list_title: str, part_number: str, existing_qty: int):
        self.choice: Optional[str] = None  # 'replace' | 'increment' | None
        self.list_title = list_title
        self.part_number = part_number
        self.existing_qty = existing_qty
        super().__init__(parent, title="Item already in this list")

    def body(self, master):
        ttk.Label(
            master,
            text=(
                f"'{self.part_number}' is already in list '{self.list_title}'.\n"
                f"Existing quantity: {self.existing_qty}.\n\n"
                "What would you like to do?"
            ),
            justify="left",
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=10, pady=10)
        return None

    def buttonbox(self):
        box = ttk.Frame(self)
        def on_replace():
            self.choice = "replace"
            self.ok()
        def on_increment():
            self.choice = "increment"
            self.ok()
        def on_cancel():
            self.choice = None
            self.cancel()
        ttk.Button(box, text="Replace quantity", command=on_replace).grid(row=0, column=0, padx=6, pady=6)
        ttk.Button(box, text="Increment quantity", command=on_increment).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(box, text="Cancel", command=on_cancel).grid(row=0, column=2, padx=6, pady=6)
        box.pack(padx=6, pady=6)


class CrossListDuplicateDialog(simpledialog.Dialog):
    def __init__(self, parent, part_number: str, occurrences: List[Tuple[str, str]]):
        # occurrences: List of (list_id, list_title)
        self.part_number = part_number
        self.occurrences = occurrences
        self.to_remove_ids: List[str] = []
        super().__init__(parent, title="Part exists in other lists")

    def body(self, master):
        ttk.Label(
            master,
            text=(
                f"The part '{self.part_number}' already exists in the following list(s).\n"
                "Select any lists you want to remove it from, or leave all unchecked to keep it in place."
            ),
            justify="left",
        ).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        self.vars: List[Tuple[str, tk.BooleanVar]] = []
        frame = ttk.Frame(master)
        frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        for idx, (list_id, title) in enumerate(self.occurrences):
            var = tk.BooleanVar(value=False)
            cb = ttk.Checkbutton(frame, text=title, variable=var)
            cb.grid(row=idx, column=0, sticky="w", pady=2)
            self.vars.append((list_id, var))
        return None

    def apply(self):
        self.to_remove_ids = [list_id for (list_id, var) in self.vars if var.get()]


class SpecialNotePopup(tk.Toplevel):
    def __init__(self, parent, part_number: str, note: str):
        super().__init__(parent)
        self.title("Special consideration")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.configure(padx=10, pady=10)
        ttk.Label(self, text=f"Part: {part_number}", font=("TkDefaultFont", 10, "bold")).grid(row=0, column=0, sticky="w")
        text = tk.Text(self, width=50, height=6, wrap="word")
        text.insert("1.0", note)
        text.configure(state="disabled")
        text.grid(row=1, column=0, sticky="nsew", pady=(6, 6))
        btn = ttk.Button(self, text="OK", command=self.destroy)
        btn.grid(row=2, column=0, sticky="e")
        self.after(8000, self._auto_close)
        self._position_near_parent(parent)

    def _position_near_parent(self, parent):
        try:
            self.update_idletasks()
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = parent.winfo_width()
            ph = parent.winfo_height()
            w = self.winfo_width()
            h = self.winfo_height()
            x = px + pw - w - 30
            y = py + ph - h - 30
            self.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            pass

    def _auto_close(self):
        if self.winfo_exists():
            self.destroy()


class SpecialConsiderationsManager(simpledialog.Dialog):
    def __init__(self, parent, initial_notes: Dict[str, str]):
        self.notes: Dict[str, str] = dict(initial_notes)
        super().__init__(parent, title="Special Considerations")

    def body(self, master):
        # Layout: left listbox of part numbers, right text of note
        main = ttk.Frame(master)
        main.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        master.rowconfigure(0, weight=1)
        master.columnconfigure(0, weight=1)

        left = ttk.Frame(main)
        left.grid(row=0, column=0, sticky="nsw")
        right = ttk.Frame(main)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        ttk.Label(left, text="Part numbers:").grid(row=0, column=0, sticky="w")
        self.listbox = tk.Listbox(left, width=28, height=16)
        self.listbox.grid(row=1, column=0, sticky="nsw")
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        btns = ttk.Frame(left)
        btns.grid(row=2, column=0, sticky="w", pady=(6, 0))
        ttk.Button(btns, text="Add", command=self._add).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(btns, text="Remove", command=self._remove).grid(row=0, column=1)

        ttk.Label(right, text="Note:").grid(row=0, column=0, sticky="w")
        self.text = tk.Text(right, width=60, height=18, wrap="word")
        self.text.grid(row=1, column=0, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        # Populate
        for pn in sorted(self.notes.keys()):
            self.listbox.insert("end", pn)

        return self.listbox

    def _on_select(self, _event=None):
        sel = self._current_selection()
        self._save_current_note(sel)
        self.text.delete("1.0", "end")
        if sel and sel in self.notes:
            self.text.insert("1.0", self.notes[sel])

    def _current_selection(self) -> Optional[str]:
        try:
            idxs = self.listbox.curselection()
            if not idxs:
                return None
            return self.listbox.get(idxs[0])
        except Exception:
            return None

    def _add(self):
        pn = simpledialog.askstring("Add part number", "Part number:", parent=self)
        if not pn:
            return
        pn_norm = normalize_part_number(pn)
        if not pn_norm:
            return
        if pn_norm in self.notes:
            messagebox.showinfo("Exists", f"{pn_norm} already has a note.")
            return
        self.notes[pn_norm] = ""
        self.listbox.insert("end", pn_norm)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set("end")
        self.listbox.event_generate("<<ListboxSelect>>")

    def _remove(self):
        sel = self._current_selection()
        if not sel:
            return
        if messagebox.askyesno("Remove", f"Remove special note for {sel}?"):
            self.notes.pop(sel, None)
            idxs = self.listbox.curselection()
            if idxs:
                self.listbox.delete(idxs[0])
            self.text.delete("1.0", "end")

    def _save_current_note(self, sel_before: Optional[str]):
        if sel_before is None:
            return
        if sel_before in self.notes:
            self.notes[sel_before] = self.text.get("1.0", "end").strip()

    def apply(self):
        # Save note for whichever is currently selected
        sel = self._current_selection()
        self._save_current_note(sel)


# ------------------------------
# List tab UI component
# ------------------------------

class ListTab:
    def __init__(self, app: "MainApp", list_data: Dict):
        self.app = app
        self.data = list_data
        self.frame = ttk.Frame(app.notebook)

        # Header: title label, rename button, status label, toggle button
        header = ttk.Frame(self.frame)
        header.pack(fill="x", padx=8, pady=6)

        self.title_var = tk.StringVar(value=self.data.get("title", "Untitled"))
        self.status_var = tk.StringVar(value=self.data.get("status", "open"))

        ttk.Label(header, textvariable=self.title_var, font=("TkDefaultFont", 12, "bold")).pack(side="left")
        ttk.Button(header, text="Rename", command=self._rename).pack(side="left", padx=(8, 0))

        ttk.Label(header, text="Status:").pack(side="left", padx=(16, 4))
        self.status_label = ttk.Label(header, textvariable=self.status_var)
        self.status_label.pack(side="left")
        self.toggle_btn = ttk.Button(header, text="Mark Closed", command=self._toggle_status)
        self.toggle_btn.pack(side="left", padx=(8, 0))
        self._refresh_status_ui()

        # Entry row
        entry_row = ttk.Frame(self.frame)
        entry_row.pack(fill="x", padx=8, pady=(0, 6))

        ttk.Label(entry_row, text="Part number:").grid(row=0, column=0, sticky="w")
        self.part_entry = ttk.Entry(entry_row, width=28)
        self.part_entry.grid(row=0, column=1, sticky="w", padx=(4, 10))
        self.part_entry.bind("<Return>", lambda e: self.add_item())

        ttk.Label(entry_row, text="Quantity:").grid(row=0, column=2, sticky="w")
        self.qty_var = tk.StringVar(value="1")
        self.qty_entry = ttk.Entry(entry_row, width=10, textvariable=self.qty_var)
        self.qty_entry.grid(row=0, column=3, sticky="w", padx=(4, 10))
        self.qty_entry.bind("<Return>", lambda e: self.add_item())

        self.add_btn = ttk.Button(entry_row, text="Add Item", command=self.add_item)
        self.add_btn.grid(row=0, column=4, sticky="w")

        # Special note hint area (optional): small label area
        self.note_hint_var = tk.StringVar(value="")
        self.note_hint_label = ttk.Label(self.frame, textvariable=self.note_hint_var, foreground="#555555")
        self.note_hint_label.pack(fill="x", padx=8)

        # Table
        table_frame = ttk.Frame(self.frame)
        table_frame.pack(fill="both", expand=True, padx=8, pady=(6, 8))

        self.tree = ttk.Treeview(table_frame, columns=("part", "qty"), show="headings", selectmode="browse")
        self.tree.heading("part", text="Part Number")
        self.tree.heading("qty", text="Quantity")
        self.tree.column("part", width=220)
        self.tree.column("qty", width=100, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<Double-1>", self._on_double_click)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)
        vsb.pack(side="right", fill="y")

        # Actions
        actions = ttk.Frame(self.frame)
        actions.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(actions, text="Edit Quantity", command=self._edit_quantity).pack(side="left")
        ttk.Button(actions, text="Remove Selected", command=self._remove_selected).pack(side="left", padx=(8, 0))

        self._load_items_into_table()
        self._refresh_add_controls()

    # Public helpers
    def get_tab_title(self) -> str:
        return self.title_var.get()

    def set_tab_title(self, title: str) -> None:
        self.title_var.set(title)

    def _refresh_status_ui(self):
        status = self.status_var.get()
        if status == "open":
            self.toggle_btn.configure(text="Mark Closed")
        else:
            self.toggle_btn.configure(text="Reopen")

    def _refresh_add_controls(self):
        is_open = self.status_var.get() == "open"
        state = "!disabled" if is_open else "disabled"
        self.add_btn.state([state])
        if is_open:
            self.part_entry.configure(state="normal")
            self.qty_entry.configure(state="normal")
        else:
            self.part_entry.configure(state="disabled")
            self.qty_entry.configure(state="disabled")

    def _load_items_into_table(self):
        self.tree.delete(*self.tree.get_children())
        for item in self.data.get("items", []):
            self.tree.insert("", "end", values=(item["part_number"], item["quantity"]))

    def _rename(self):
        dlg = RenameDialog(self.frame, self.get_tab_title())
        if dlg.new_title:
            self.data["title"] = dlg.new_title
            self.data["updated_at"] = now_iso()
            self.set_tab_title(dlg.new_title)
            self.app.refresh_tab_titles()
            self.app.save_all()

    def _toggle_status(self):
        current = self.status_var.get()
        new_status = "closed" if current == "open" else "open"
        self.status_var.set(new_status)
        self.data["status"] = new_status
        self.data["updated_at"] = now_iso()
        self._refresh_status_ui()
        self._refresh_add_controls()
        self.app.save_all()

    def _on_double_click(self, _event=None):
        self._edit_quantity()

    def _edit_quantity(self):
        sel = self.tree.selection()
        if not sel:
            return
        item_values = self.tree.item(sel[0], "values")
        part = item_values[0]
        current_qty = int(item_values[1])
        answer = simpledialog.askinteger("Edit quantity", f"Set quantity for {part}:", initialvalue=current_qty, parent=self.frame, minvalue=0)
        if answer is None:
            return
        self._upsert_item(part, answer, mode="replace")

    def _remove_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        part = self.tree.item(sel[0], "values")[0]
        if messagebox.askyesno("Remove", f"Remove {part} from this list?"):
            items = self.data.get("items", [])
            items = [it for it in items if normalize_part_number(it["part_number"]) != normalize_part_number(part)]
            self.data["items"] = items
            self.data["updated_at"] = now_iso()
            self._load_items_into_table()
            self.app.save_all()

    def add_item(self):
        if self.status_var.get() != "open":
            return
        part_raw = self.part_entry.get()
        part = normalize_part_number(part_raw)
        if not part:
            return
        try:
            qty = int(self.qty_var.get().strip())
        except Exception:
            messagebox.showerror("Invalid quantity", "Please enter a valid integer quantity.")
            return
        if qty < 0:
            messagebox.showerror("Invalid quantity", "Quantity cannot be negative.")
            return

        # Check special note
        note = self.app.datastore.get_special_notes().get(part)
        if note:
            SpecialNotePopup(self.app.root, part, note)
            self.note_hint_var.set(f"Special note present for {part}")
        else:
            self.note_hint_var.set("")

        # Check duplicate in same list
        existing = self._find_item_in_this_list(part)
        if existing is not None:
            dlg = SameListDuplicateDialog(self.frame, self.get_tab_title(), part, existing)
            if dlg.choice == "replace":
                self._upsert_item(part, qty, mode="replace")
            elif dlg.choice == "increment":
                self._upsert_item(part, qty, mode="increment")
            return

        # Check duplicates across other lists
        occurrences = self.app.find_part_in_other_lists(current_list_id=self.data["id"], part_number=part)
        if occurrences:
            dlg = CrossListDuplicateDialog(self.frame, part, occurrences)
            if dlg.to_remove_ids:
                self.app.remove_part_from_lists(part, dlg.to_remove_ids)

        # Finally, insert new item
        self._upsert_item(part, qty, mode="insert")

    def _find_item_in_this_list(self, part_number: str) -> Optional[int]:
        for item in self.data.get("items", []):
            if normalize_part_number(item["part_number"]) == part_number:
                return int(item["quantity"])
        return None

    def _upsert_item(self, part_number: str, qty: int, mode: str):
        items = list(self.data.get("items", []))
        updated = False
        for item in items:
            if normalize_part_number(item["part_number"]) == part_number:
                if mode == "replace":
                    item["quantity"] = int(qty)
                elif mode == "increment":
                    item["quantity"] = int(item["quantity"]) + int(qty)
                elif mode == "insert":
                    # Should not happen, but treat as replace
                    item["quantity"] = int(qty)
                updated = True
                break
        if not updated:
            items.append({"part_number": part_number, "quantity": int(qty)})
        self.data["items"] = items
        self.data["updated_at"] = now_iso()
        self._load_items_into_table()
        self.app.save_all()
        self.part_entry.delete(0, "end")
        self.qty_var.set("1")
        self.part_entry.focus_set()


# ------------------------------
# Main application
# ------------------------------

class MainApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("820x520")
        self.datastore = DataStore(DATA_FILE)

        self._build_menu()

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, anchor="w")
        status_bar.pack(fill="x", side="bottom")

        # Load tabs from datastore
        self.tabs_by_id: Dict[str, ListTab] = {}
        lists = self.datastore.get_lists()
        if not lists:
            self._create_new_list(prompt_for_title=True)
        else:
            for list_data in lists:
                self._add_tab_for_list(list_data)
        self.refresh_tab_titles()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # Menu construction
    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New List", command=lambda: self._create_new_list(prompt_for_title=True))
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_all)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_close)
        menubar.add_cascade(label="File", menu=file_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Special Considerations...", command=self._open_special_considerations)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def _about(self):
        messagebox.showinfo(APP_TITLE, "Parts List Manager\n\nManage multiple lists of part numbers and quantities, with duplicate warnings and special considerations.")

    def _open_special_considerations(self):
        dlg = SpecialConsiderationsManager(self.root, self.datastore.get_special_notes())
        # After closing dialog, save
        self.datastore.set_special_notes(dlg.notes)
        self.status_var.set("Special considerations updated")

    # Tabs and lists
    def _create_new_list(self, prompt_for_title: bool = False):
        title = "New List"
        if prompt_for_title:
            title_input = simpledialog.askstring("New List", "Enter list title:", parent=self.root)
            if title_input:
                title = title_input.strip()
        list_data = {
            "id": str(uuid.uuid4()),
            "title": title if title else "Untitled",
            "status": "open",
            "items": [],
            "created_at": now_iso(),
            "updated_at": now_iso(),
        }
        # Insert at end
        lists = self.datastore.get_lists()
        lists.append(list_data)
        self.datastore.set_lists(lists)
        self._add_tab_for_list(list_data)
        self.refresh_tab_titles()
        self.notebook.select(self.frame_for_list_id(list_data["id"]))
        self.status_var.set(f"Created list '{list_data['title']}'")

    def _add_tab_for_list(self, list_data: Dict):
        tab = ListTab(self, list_data)
        self.tabs_by_id[list_data["id"]] = tab
        self.notebook.add(tab.frame, text=list_data.get("title", "Untitled"))

    def refresh_tab_titles(self):
        # Ensure tab text matches titles
        for list_id, tab in self.tabs_by_id.items():
            index = self.notebook.index(tab.frame)
            title = tab.get_tab_title()
            status = tab.status_var.get()
            label = f"{title} ({status})"
            self.notebook.tab(index, text=label)
        self.save_all()

    def frame_for_list_id(self, list_id: str):
        return self.tabs_by_id[list_id].frame

    def save_all(self):
        # Serialize all current tabs to datastore
        lists_out: List[Dict] = []
        for list_id, tab in self.tabs_by_id.items():
            lists_out.append(tab.data)
        self.datastore.set_lists(lists_out)
        self.status_var.set("Saved")

    # Duplicate handling across lists
    def find_part_in_other_lists(self, current_list_id: str, part_number: str) -> List[Tuple[str, str]]:
        occurrences: List[Tuple[str, str]] = []
        for list_data in self.datastore.get_lists():
            if list_data["id"] == current_list_id:
                continue
            for item in list_data.get("items", []):
                if normalize_part_number(item["part_number"]) == part_number:
                    occurrences.append((list_data["id"], list_data.get("title", "Untitled")))
                    break
        return occurrences

    def remove_part_from_lists(self, part_number: str, list_ids: List[str]) -> None:
        lists = self.datastore.get_lists()
        changed = False
        for list_data in lists:
            if list_data["id"] in list_ids:
                before = len(list_data.get("items", []))
                list_data["items"] = [
                    it for it in list_data.get("items", [])
                    if normalize_part_number(it["part_number"]) != part_number
                ]
                after = len(list_data.get("items", []))
                if after != before:
                    list_data["updated_at"] = now_iso()
                    changed = True
                # Also update UI if tab is open
                if list_data["id"] in self.tabs_by_id:
                    self.tabs_by_id[list_data["id"]]._load_items_into_table()
        if changed:
            self.save_all()

    def _on_close(self):
        self.save_all()
        self.root.destroy()


# ------------------------------
# Entrypoint
# ------------------------------

def main():
    root = tk.Tk()
    # Ensure ttk theme looks decent
    try:
        if sys.platform.startswith("win"):
            ttk.Style().theme_use("vista")
        else:
            ttk.Style().theme_use("clam")
    except Exception:
        pass
    MainApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()