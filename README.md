# Parts List Manager

A desktop application for managing multiple parts lists with duplicate detection and special considerations. Perfect for organizing large orders and avoiding duplicate items.

## Features

- **Multiple Lists**: Create and manage multiple parts lists with custom titles
- **List Status**: Each list can be "open" or "closed" 
- **Duplicate Detection**: 
  - Warns when adding a part that already exists in the same list
  - Warns when adding a part that exists in other lists
- **Special Considerations**: Add notes for specific part numbers that appear as popups
- **Tabbed Interface**: Easy navigation between lists with visual status indicators
- **Data Persistence**: All data is automatically saved to `parts_data.json`

## How to Run

Make sure you have Python 3 installed, then run:

```bash
python3 parts_manager.py
```

## Usage

### Creating Lists
1. Click "New List" to create a new parts list
2. Enter a title for your list
3. The list will appear as a new tab

### Adding Parts
1. Select a list tab
2. Enter the part number and quantity
3. Press Enter or click "Add Part"
4. The program will check for duplicates and special considerations

### List Management
- **Close List**: Mark a list as closed (prevents adding new parts)
- **Reopen List**: Reopen a closed list
- **Delete List**: Permanently delete a list

### Special Considerations
1. Click "Manage" in the Special Considerations section
2. Add part numbers with special notes
3. When these parts are added to any list, a popup will show the note

### Right-Click Menu
Right-click on any part in a list to:
- Edit quantity
- Remove part
- Add special consideration

## Data Storage

All data is stored in `parts_data.json` in the same directory as the script. This file is automatically created and updated.

## Visual Indicators

- 📝 = Open list
- 🔒 = Closed list