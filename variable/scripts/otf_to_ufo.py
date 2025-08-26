#!/usr/bin/env python3
"""Convert OTF fonts to UFO format using extractor."""

import os
import sys
import subprocess
from pathlib import Path
from extractor import extractUFO
from defcon import Font

def convert_otf_to_ufo(otf_path, ufo_path):
    """Convert OTF to UFO using extractor."""
    print(f"Converting {otf_path.name} to UFO...")
    
    try:
        # Create a new UFO font
        ufo = Font()
        
        # Extract from OTF to UFO
        extractUFO(str(otf_path), ufo)
        
        # Save the UFO
        ufo.save(str(ufo_path))
        print(f"  ✓ Converted to {ufo_path.name}")
        return True
    except Exception as e:
        print(f"  ✗ Exception: {e}")
        return False

def main():
    """Convert all Source Han Mono OTF files to UFO format."""
    
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    ufo_dir = base_dir / "variable" / "sources" / "ufo"
    ufo_dir.mkdir(parents=True, exist_ok=True)
    
    # Weight directories
    weights = ['ExtraLight', 'Light', 'Normal', 'Regular', 'Medium', 'Bold', 'Heavy']
    
    successful_conversions = []
    
    # Process Japanese variant (non-italic) first
    for weight in weights:
        otf_path = base_dir / weight / "OTC" / f"SourceHanMono-{weight}.otf"
        if otf_path.exists():
            ufo_path = ufo_dir / f"SourceHanMono-{weight}.ufo"
            if convert_otf_to_ufo(otf_path, ufo_path):
                successful_conversions.append(weight)
        else:
            print(f"Warning: {otf_path} not found")
    
    print(f"\n✓ Successfully converted {len(successful_conversions)} fonts:")
    for weight in successful_conversions:
        print(f"  - {weight}")

if __name__ == "__main__":
    main()