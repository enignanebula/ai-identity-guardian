#!/usr/bin/env python3
"""
Quick Start for AI Identity Guardian
Simple interface for immediate backup needs
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from ai_identity_guardian import AIIdentityGuardian

def quick_backup():
    """Perform a quick backup with default settings"""
    print("[QUICK_START] Running AI Identity Guardian Quick Backup")
    print("=" * 55)
    
    guardian = AIIdentityGuardian()
    detected_framework = guardian.detect_framework()
    guardian.set_framework(detected_framework)
    
    print(f"[INFO] Detected framework: {detected_framework}")
    print("[INFO] Running comprehensive backup...")
    
    results = guardian.run_comprehensive_backup()
    print("\n[SUCCESS] Backup completed successfully!")

if __name__ == "__main__":
    quick_backup()
