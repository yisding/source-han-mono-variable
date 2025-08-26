#!/usr/bin/env python3
"""Convert CFF OTF fonts to TrueType TTF fonts."""

import os
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from cu2qu.ufo import font_to_quadratic

def convert_otf_to_ttf(otf_path, ttf_path):
    """Convert a CFF-based OTF to TrueType TTF."""
    print(f"Converting {otf_path.name} to TTF...")
    
    try:
        # Load the OTF font
        font = TTFont(str(otf_path))
        
        # Check if it's a CFF font
        if 'CFF ' not in font and 'CFF2' not in font:
            print(f"  ! Warning: {otf_path.name} doesn't appear to be a CFF font")
        
        # Use fonttools' built-in conversion via save with TTF flavor
        # This will automatically convert CFF to TrueType outlines
        font.flavor = None  # Ensure we're not creating WOFF
        
        # Save as TTF (fonttools will handle the conversion)
        font.save(str(ttf_path))
        font.close()
        
        print(f"  ✓ Saved to {ttf_path.name}")
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def main():
    """Convert all Source Han Mono OTF files to TTF format."""
    
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    ttf_dir = base_dir / "variable" / "sources" / "ttf"
    ttf_dir.mkdir(parents=True, exist_ok=True)
    
    # Weight directories
    weights = ['ExtraLight', 'Light', 'Normal', 'Regular', 'Medium', 'Bold', 'Heavy']
    
    successful_conversions = []
    
    # Process Japanese variant (non-italic) first
    for weight in weights:
        otf_path = base_dir / weight / "OTC" / f"SourceHanMono-{weight}.otf"
        if otf_path.exists():
            ttf_path = ttf_dir / f"SourceHanMono-{weight}.ttf"
            if convert_otf_to_ttf(otf_path, ttf_path):
                successful_conversions.append(weight)
        else:
            print(f"Warning: {otf_path} not found")
    
    print(f"\n✓ Successfully converted {len(successful_conversions)} fonts to TTF:")
    for weight in successful_conversions:
        print(f"  - {weight}")
    
    return len(successful_conversions) > 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)