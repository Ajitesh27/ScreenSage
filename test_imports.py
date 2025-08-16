#!/usr/bin/env python3

import sys
import os

# Add the .pythonlibs to path
sys.path.insert(0, "/home/runner/workspace/.pythonlibs/lib/python3.11/site-packages")

print("Testing imports...")

try:
    import streamlit
    print("✓ streamlit works")
except ImportError as e:
    print(f"✗ streamlit failed: {e}")

try:
    import numpy
    print("✓ numpy works")
except ImportError as e:
    print(f"✗ numpy failed: {e}")

try:
    import pandas
    print("✓ pandas works")
except ImportError as e:
    print(f"✗ pandas failed: {e}")

try:
    import PIL
    print("✓ pillow works")
except ImportError as e:
    print(f"✗ pillow failed: {e}")

try:
    import pytesseract
    print("✓ pytesseract works")
except ImportError as e:
    print(f"✗ pytesseract failed: {e}")

try:
    import anthropic
    print("✓ anthropic works")
except ImportError as e:
    print(f"✗ anthropic failed: {e}")

try:
    import sentence_transformers
    print("✓ sentence_transformers works")
except ImportError as e:
    print(f"✗ sentence_transformers failed: {e}")

try:
    import sklearn
    print("✓ scikit-learn works")
except ImportError as e:
    print(f"✗ scikit-learn failed: {e}")

# Check environment variables
print("\nEnvironment variables:")
print(f"ANTHROPIC_API_KEY: {'Set' if os.getenv('ANTHROPIC_API_KEY') else 'Not set'}")
print(f"OPENAI_API_KEY: {'Set' if os.getenv('OPENAI_API_KEY') else 'Not set'}")