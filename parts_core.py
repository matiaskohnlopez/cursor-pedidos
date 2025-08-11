#!/usr/bin/env python3
"""
Parts List Manager - Core Logic
Business logic without GUI dependencies for testing.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional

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
    def __init__(self, data_file: str = "/workspace/parts_data.json"):
        self.lists: Dict[str, PartsList] = {}
        self.special_considerations = SpecialConsiderations()
        self.data_file = data_file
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
            return True
        except Exception as e:
            print(f"Save Error: Failed to save data: {str(e)}")
            return False
    
    def load_data(self):
        """Load data from JSON file"""
        if not os.path.exists(self.data_file):
            return True
        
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
            return True
        except Exception as e:
            print(f"Load Error: Failed to load data: {str(e)}")
            return False