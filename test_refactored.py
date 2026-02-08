import sys
import os

# Add the current directory to the Python path so we can import sheduller
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sheduller import main

if __name__ == "__main__":
    main()