#!/usr/bin/env python3
"""
Test script to verify all modules import correctly
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def test_imports():
    """Test all module imports"""
    try:
        print("Testing imports...")
        
        # Test GUI imports
        print("Testing GUI module...")
        from gui.main_window import CallOfDragonsFarmerGUI
        print("✓ GUI module imported successfully")
        
        # Test automation imports
        print("Testing automation modules...")
        from automation.task_manager import TaskManager
        from automation.image_validator import ImageValidator
        print("✓ Automation modules imported successfully")
        
        # Test emulator imports
        print("Testing emulator module...")
        from emulator.ldplayer_controller import LDPlayerController
        print("✓ Emulator module imported successfully")
        
        print("\n✓ All modules imported successfully!")
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality without requiring LDPlayer"""
    try:
        print("\nTesting basic functionality...")
        
        # Test task manager
        from automation.task_manager import TaskManager
        task_manager = TaskManager()
        tasks = task_manager.get_all_tasks()
        print(f"✓ Task manager created with {len(tasks)} tasks")
        
        # Test image validator (without ADB)
        from automation.image_validator import ImageValidator
        image_validator = ImageValidator()
        guide_path = image_validator.create_reference_images_guide()
        print(f"✓ Image validator created, guide saved to: {guide_path}")
        
        # Test LDPlayer controller (without actual LDPlayer)
        from emulator.ldplayer_controller import LDPlayerController
        controller = LDPlayerController()
        print("✓ LDPlayer controller created")
        
        print("\n✓ Basic functionality test passed!")
        return True
        
    except Exception as e:
        print(f"✗ Functionality test error: {e}")
        return False

if __name__ == "__main__":
    print("Call of Dragons Farmer - Module Test")
    print("=" * 40)
    
    success = test_imports()
    if success:
        success = test_basic_functionality()
    
    if success:
        print("\n🎉 All tests passed! The application should work correctly.")
        print("\nNext steps:")
        print("1. Install LDPlayer if not already installed")
        print("2. Set up Call of Dragons game in emulator")
        print("3. Run 'python main.py' to start the GUI application")
    else:
        print("\n❌ Some tests failed. Please check the error messages above.")
        sys.exit(1)
