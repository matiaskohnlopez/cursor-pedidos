# Parts List Manager - Testing Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.6 or higher
- tkinter (usually included with Python, but if missing):
  - **Ubuntu/Debian**: `sudo apt-get install python3-tk`
  - **macOS**: `brew install python-tk`
  - **Windows**: Usually included with Python

### Files
- `parts_manager.py` - Main GUI application
- `parts_core.py` - Core business logic (GUI-independent)
- `test_parts_manager.py` - Test suite and sample data generator

## 🧪 Testing Options

### 1. Automated Core Testing
```bash
python3 test_parts_manager.py
```
This runs:
- ✅ All automated tests for core functionality
- 📝 Creates sample data for manual testing
- 📋 Shows manual testing guide
- 💻 Demonstrates programmatic usage

### 2. GUI Application Testing
```bash
python3 parts_manager.py
```
Launches the full GUI application with sample data.

### 3. Core Functionality Only
```bash
python3 test_parts_manager.py --demo
```
Demonstrates core functionality without GUI.

## 🔍 What Gets Tested

### ✅ Automated Tests
1. **List Creation** - Creating multiple lists with unique titles
2. **Part Addition** - Adding parts with quantities to lists
3. **Duplicate Detection** - Within same list and across different lists
4. **Special Considerations** - Adding and retrieving special notes
5. **List Status Management** - Opening and closing lists
6. **Data Persistence** - Saving and loading from JSON file

### 🖱️ Manual GUI Tests

#### Basic Operations
1. **Create New List**
   - Click "New List"
   - Enter title: "Test Order"
   - Verify new tab appears with 📝 icon

2. **Add Parts**
   - Enter part number: "TEST001"
   - Enter quantity: "50"
   - Press Enter or click "Add Part"
   - Verify part appears in table

3. **Duplicate Detection - Same List**
   - Try adding "TEST001" again
   - Should show popup: "Part already exists with quantity X"
   - Choose to update quantity or cancel

4. **Duplicate Detection - Different Lists**
   - Create second list: "Test Order 2"
   - Try adding "TEST001"
   - Should warn: "Part exists in: Test Order"
   - Choose to add anyway or cancel

#### Special Considerations
1. **Add Special Consideration**
   - Click "Manage" in Special Considerations section
   - Add part "TEST001" with note: "Handle with care"
   - Click "Add"

2. **Test Special Consideration Popup**
   - Create new list
   - Add "TEST001" 
   - Should show popup with special consideration

#### List Management
1. **Close List**
   - Select a list tab
   - Click "Close List"
   - Verify tab shows 🔒 icon
   - Try adding parts - should be prevented

2. **Reopen List**
   - Click "Reopen List"
   - Verify tab shows 📝 icon
   - Can add parts again

3. **Delete List**
   - Click "Delete List"
   - Confirm deletion
   - Verify list tab disappears

#### Right-Click Menu
1. **Edit Quantity**
   - Right-click any part in list
   - Select "Edit Quantity"
   - Change quantity and confirm

2. **Remove Part**
   - Right-click any part
   - Select "Remove Part"
   - Confirm removal

3. **Add Special Consideration**
   - Right-click any part
   - Select "Add Special Consideration"
   - Add note and confirm

#### Data Persistence
1. **Save and Reload**
   - Add several lists and parts
   - Close application
   - Restart: `python3 parts_manager.py`
   - Verify all data is preserved
   - Check `parts_data.json` file exists

#### Error Handling
1. **Invalid Inputs**
   - Try entering letters for quantity
   - Try negative quantities
   - Try empty part numbers

2. **Duplicate List Names**
   - Try creating lists with same title
   - Should show error message

## 📊 Sample Data

The test suite creates realistic sample data:

### Lists Created:
- **Electronics Order** (Open) - 3 parts
- **Mechanical Parts** (Closed) - 3 parts  
- **Hardware Order** (Open) - 2 parts

### Parts Include:
- `RES001` - Resistor (100 qty)
- `CAP002` - Capacitor (50 qty) 
- `IC003` - Integrated Circuit (25 qty)
- `BOLT001` - Bolt (exists in 2 lists - tests duplicate detection)
- `NUT002` - Nut (200 qty)
- `WASHER003` - Washer (400 qty)
- `SCREW001` - Screw (100 qty)

### Special Considerations:
- `IC003`: "ESD sensitive - handle with antistatic precautions"
- `BOLT001`: "Check torque specification - high strength required"
- `CAP002`: "Temperature sensitive - store in cool environment"

## 🎯 Success Criteria

### All Tests Should Pass ✅
- No error messages during automated tests
- All GUI functions work as expected
- Data persists between sessions
- Duplicate warnings appear correctly
- Special considerations show up as popups
- List status changes work properly

### Expected Behaviors
- **Part numbers are case-insensitive** (converted to uppercase)
- **Quantities must be positive integers**
- **List titles must be unique**
- **Closed lists prevent adding new parts**
- **Data saves automatically after each operation**
- **Visual indicators show list status** (📝 open, 🔒 closed)

## 🐛 Troubleshooting

### Common Issues

1. **"ModuleNotFoundError: No module named 'tkinter'"**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install python3-tk
   
   # macOS
   brew install python-tk
   ```

2. **Application won't start**
   - Check Python version: `python3 --version` (needs 3.6+)
   - Verify tkinter: `python3 -c "import tkinter"`

3. **Data not saving**
   - Check file permissions in the directory
   - Look for error messages in terminal

4. **GUI appears but is unresponsive**
   - Close and restart the application
   - Check if file is being edited elsewhere

## 📝 Test Scenarios

### Scenario 1: Basic Workflow
1. Create "Project A" list
2. Add parts: PART001 (10), PART002 (25)
3. Create "Project B" list  
4. Add PART001 to Project B - should warn about duplicate
5. Add special consideration to PART001
6. Close Project A
7. Try to add part to closed Project A - should be prevented

### Scenario 2: Data Management
1. Create multiple lists with various parts
2. Add special considerations
3. Close application
4. Restart and verify all data is preserved
5. Edit quantities and remove some parts
6. Close and restart again - verify changes persisted

### Scenario 3: Error Testing
1. Try invalid quantities (negative, text, zero)
2. Try creating lists with duplicate names
3. Try operations with no list selected
4. Test with very long part numbers and quantities

## 🎉 Expected Results

After successful testing, you should have:
- ✅ Confidence that all features work correctly
- 📊 Sample data to explore the application
- 🛡️ Verification that data is safely persisted
- 🚀 Ready-to-use parts management system

The application is designed to help manage large orders by:
- Preventing duplicate parts across lists
- Tracking special requirements for parts
- Organizing multiple concurrent orders
- Maintaining data integrity between sessions