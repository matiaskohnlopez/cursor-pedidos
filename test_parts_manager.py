#!/usr/bin/env python3
"""
Test script for Parts List Manager
This script demonstrates how to test the application functionality.
"""

import os
import json
import sys
from parts_core import PartsManager, SpecialConsiderations

def test_core_functionality():
    """Test the core functionality without GUI"""
    print("🧪 Testing Core Functionality...")
    
    # Remove existing data file for clean test
    data_file = "/workspace/test_parts_data.json"
    if os.path.exists(data_file):
        os.remove(data_file)
    
    # Create manager instance
    manager = PartsManager(data_file)
    
    # Test 1: Create lists
    print("\n1️⃣ Testing List Creation...")
    assert manager.create_list("Order 2024-001"), "Failed to create first list"
    assert manager.create_list("Order 2024-002"), "Failed to create second list"
    assert not manager.create_list("Order 2024-001"), "Should not allow duplicate list names"
    print("✅ List creation works correctly")
    
    # Test 2: Add parts to lists
    print("\n2️⃣ Testing Part Addition...")
    list1 = manager.lists["Order 2024-001"]
    list2 = manager.lists["Order 2024-002"]
    
    assert list1.add_part("ABC123", 10), "Failed to add part to list 1"
    assert list1.add_part("DEF456", 5), "Failed to add second part to list 1"
    assert not list1.add_part("ABC123", 20), "Should not allow duplicate parts in same list"
    print("✅ Part addition works correctly")
    
    # Test 3: Cross-list duplicate detection
    print("\n3️⃣ Testing Cross-list Duplicate Detection...")
    duplicates = manager.find_part_in_other_lists("ABC123", "Order 2024-002")
    assert "Order 2024-001" in duplicates, "Should find ABC123 in Order 2024-001"
    
    duplicates = manager.find_part_in_other_lists("XYZ999", "Order 2024-002")
    assert len(duplicates) == 0, "Should not find non-existent part"
    print("✅ Cross-list duplicate detection works correctly")
    
    # Test 4: Special considerations
    print("\n4️⃣ Testing Special Considerations...")
    manager.special_considerations.add_consideration("ABC123", "Requires special handling - fragile")
    consideration = manager.special_considerations.get_consideration("ABC123")
    assert consideration == "Requires special handling - fragile", "Special consideration not saved correctly"
    
    no_consideration = manager.special_considerations.get_consideration("DEF456")
    assert no_consideration is None, "Should return None for parts without considerations"
    print("✅ Special considerations work correctly")
    
    # Test 5: List status changes
    print("\n5️⃣ Testing List Status Changes...")
    assert list1.status == "open", "New list should be open"
    list1.close_list()
    assert list1.status == "closed", "List should be closed"
    assert list1.date_closed is not None, "Should have close date"
    
    list1.reopen_list()
    assert list1.status == "open", "List should be open again"
    assert list1.date_closed is None, "Close date should be cleared"
    print("✅ List status changes work correctly")
    
    # Test 6: Data persistence
    print("\n6️⃣ Testing Data Persistence...")
    manager.save_data()
    assert os.path.exists(data_file), "Data file should be created"
    
    # Create new manager and load data
    new_manager = PartsManager(data_file)
    assert len(new_manager.lists) == 2, "Should load 2 lists"
    assert "ABC123" in new_manager.lists["Order 2024-001"].parts, "Should load parts"
    assert new_manager.special_considerations.get_consideration("ABC123") is not None, "Should load special considerations"
    print("✅ Data persistence works correctly")
    
    # Clean up test file
    if os.path.exists(data_file):
        os.remove(data_file)
    
    print("\n🎉 All core functionality tests passed!")
    return True

def create_sample_data():
    """Create sample data for manual testing"""
    print("\n📝 Creating Sample Data for Manual Testing...")
    
    manager = PartsManager()
    
    # Create sample lists
    manager.create_list("Electronics Order")
    manager.create_list("Mechanical Parts")
    manager.create_list("Hardware Order")
    
    # Add sample parts
    electronics = manager.lists["Electronics Order"]
    electronics.add_part("RES001", 100)  # Resistor
    electronics.add_part("CAP002", 50)   # Capacitor
    electronics.add_part("IC003", 25)    # Integrated Circuit
    
    mechanical = manager.lists["Mechanical Parts"]
    mechanical.add_part("BOLT001", 200)  # Bolt
    mechanical.add_part("NUT002", 200)   # Nut
    mechanical.add_part("WASHER003", 400) # Washer
    
    hardware = manager.lists["Hardware Order"]
    hardware.add_part("SCREW001", 100)   # Screw
    hardware.add_part("BOLT001", 150)    # Same as mechanical - will trigger duplicate warning
    
    # Add special considerations
    manager.special_considerations.add_consideration("IC003", "ESD sensitive - handle with antistatic precautions")
    manager.special_considerations.add_consideration("BOLT001", "Check torque specification - high strength required")
    manager.special_considerations.add_consideration("CAP002", "Temperature sensitive - store in cool environment")
    
    # Close one list to test status
    mechanical.close_list()
    
    manager.save_data()
    print("✅ Sample data created successfully!")
    
    print("\n📋 Sample Data Summary:")
    print("- Electronics Order (OPEN): 3 parts")
    print("- Mechanical Parts (CLOSED): 3 parts") 
    print("- Hardware Order (OPEN): 2 parts")
    print("- 3 special considerations added")
    print("- BOLT001 exists in both Mechanical and Hardware lists")

def print_manual_test_guide():
    """Print a guide for manual testing"""
    print("\n" + "="*60)
    print("📋 MANUAL TESTING GUIDE")
    print("="*60)
    
    print("\n🚀 1. START THE APPLICATION:")
    print("   python3 parts_manager.py")
    print("   Note: Requires tkinter. If not available, install with:")
    print("   sudo apt-get install python3-tk  # On Ubuntu/Debian")
    print("   brew install python-tk  # On macOS")
    
    print("\n🧪 2. TEST BASIC FUNCTIONALITY:")
    print("   • Create a new list: Click 'New List', enter 'Test Order'")
    print("   • Add a part: Enter 'TEST001' and quantity '10'")
    print("   • Verify part appears in the table")
    print("   • Try adding the same part again - should warn about duplicate")
    
    print("\n🔍 3. TEST DUPLICATE DETECTION:")
    print("   • Create another list: 'Test Order 2'")
    print("   • Try adding 'TEST001' again - should warn it exists in other list")
    print("   • Choose to add anyway or cancel")
    
    print("\n⚠️ 4. TEST SPECIAL CONSIDERATIONS:")
    print("   • Click 'Manage' in Special Considerations")
    print("   • Add consideration for 'TEST001': 'This is a test part'")
    print("   • Create new list and add 'TEST001' - should show popup")
    
    print("\n🔒 5. TEST LIST STATUS:")
    print("   • Close a list using 'Close List' button")
    print("   • Verify tab shows lock icon (🔒)")
    print("   • Try adding parts to closed list - should prevent it")
    print("   • Reopen the list")
    
    print("\n🖱️ 6. TEST RIGHT-CLICK MENU:")
    print("   • Right-click on any part in the list")
    print("   • Test 'Edit Quantity' - change the quantity")
    print("   • Test 'Remove Part' - remove a part")
    print("   • Test 'Add Special Consideration'")
    
    print("\n💾 7. TEST DATA PERSISTENCE:")
    print("   • Close the application")
    print("   • Restart it - all data should be preserved")
    print("   • Check that parts_data.json file is created")
    
    print("\n🎯 8. TEST ERROR HANDLING:")
    print("   • Try entering invalid quantities (letters, negative numbers)")
    print("   • Try creating lists with duplicate names")
    print("   • Try operations with no list selected")
    
    print("\n" + "="*60)

def demonstrate_core_usage():
    """Demonstrate how to use the core functionality programmatically"""
    print("\n" + "="*60)
    print("💻 PROGRAMMATIC USAGE EXAMPLE")
    print("="*60)
    
    # Create manager
    manager = PartsManager("/workspace/demo_data.json")
    
    print("\n📝 Creating lists and adding parts...")
    
    # Create lists
    manager.create_list("Demo Order 1")
    manager.create_list("Demo Order 2")
    
    # Add parts
    list1 = manager.lists["Demo Order 1"]
    list1.add_part("PART001", 50)
    list1.add_part("PART002", 25)
    
    list2 = manager.lists["Demo Order 2"]
    list2.add_part("PART003", 100)
    
    # Add special consideration
    manager.special_considerations.add_consideration("PART001", "Handle with care")
    
    # Demonstrate duplicate detection
    duplicates = manager.find_part_in_other_lists("PART001", "Demo Order 2")
    print(f"PART001 found in other lists: {duplicates}")
    
    # Show special consideration
    consideration = manager.special_considerations.get_consideration("PART001")
    print(f"Special consideration for PART001: {consideration}")
    
    # Close a list
    list1.close_list()
    print(f"Demo Order 1 status: {list1.status}")
    
    # Save data
    manager.save_data()
    print("Data saved to demo_data.json")
    
    # Show current state
    print(f"\nCurrent lists: {list(manager.lists.keys())}")
    for title, parts_list in manager.lists.items():
        print(f"  {title} ({parts_list.status}): {len(parts_list.parts)} parts")

if __name__ == "__main__":
    print("Parts List Manager - Test Suite")
    print("="*40)
    
    if len(sys.argv) > 1 and sys.argv[1] == "--sample-data":
        create_sample_data()
    elif len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demonstrate_core_usage()
    else:
        # Run automated tests
        try:
            test_core_functionality()
            create_sample_data()
            print_manual_test_guide()
            demonstrate_core_usage()
            
        except Exception as e:
            print(f"\n❌ Test failed: {str(e)}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    print(f"\n🎉 Testing complete!")
    print(f"\nTo run the GUI application (requires tkinter):")
    print(f"   python3 parts_manager.py")
    print(f"\nTo test core functionality only:")
    print(f"   python3 test_parts_manager.py")
    print(f"\nThe application will start with sample data for testing.")