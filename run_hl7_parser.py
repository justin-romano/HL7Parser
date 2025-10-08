"""
HL7 Parser Application Launcher
Run this script to start the HL7 Message Parser GUI
"""

import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from hl7_parser_enhanced import main
    
    if __name__ == '__main__':
        print("Starting HL7 Message Parser...")
        print("Dependencies: PyQt5, hl7")
        print("-" * 50)
        main()
        
except ImportError as e:
    print(f"Import Error: {e}")
    print("\nPlease install required dependencies:")
    print("pip install PyQt5 hl7")
    sys.exit(1)
except Exception as e:
    print(f"Error starting application: {e}")
    sys.exit(1)
