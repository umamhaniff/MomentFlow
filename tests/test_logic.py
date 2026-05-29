import os
import sys
import shutil

# Add src to system path to import modules from src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import file_manager

def test_file_manager():
    # Setup test env
    test_dir = "test_data"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir)
    
    # Create dummy file
    dummy_file = os.path.join(test_dir, "test.txt")
    with open(dummy_file, "w") as f:
        f.write("dummy")
        
    print("Testing get_media_date...")
    date_str = file_manager.get_media_date(dummy_file)
    print(f"Detected date (fallback): {date_str}")
    
    print("\nTesting get_safe_path...")
    path1 = file_manager.get_safe_path(test_dir, "test.txt")
    print(f"Path 1 (exists): {path1}") # Should be test (1).txt since test.txt exists
    
    print("\nTesting move_file...")
    # Move to moments
    target_root = "test_output"
    if os.path.exists(target_root):
        shutil.rmtree(target_root)
        
    final_path = file_manager.move_file(dummy_file, target_root, "moments")
    print(f"Moved to: {final_path}")
    
    if os.path.exists(final_path):
        print("SUCCESS: File moved correctly.")
    else:
        print("FAILED: File not found at target.")

    # Cleanup
    shutil.rmtree(test_dir)
    shutil.rmtree(target_root)

if __name__ == "__main__":
    test_file_manager()
