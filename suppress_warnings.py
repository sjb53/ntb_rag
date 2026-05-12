#!/usr/bin/env python3
"""
Add this to the top of your scripts to suppress ChromaDB telemetry warnings
"""
import warnings
import logging

# Suppress ChromaDB telemetry warnings
warnings.filterwarnings('ignore', message='.*telemetry.*')
warnings.filterwarnings('ignore', message='.*capture.*')

# Optionally suppress ChromaDB logs
logging.getLogger('chromadb').setLevel(logging.ERROR)

print("✅ ChromaDB warnings suppressed")
