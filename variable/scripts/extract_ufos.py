#!/usr/bin/env python3
"""Extract UFO sources from OTF fonts for variable font creation."""

import os
import sys
from pathlib import Path
from defcon import Font
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen

def otf_to_ufo(otf_path, ufo_path):
    """Convert an OTF font to UFO format."""
    print(f"Converting {otf_path.name} to UFO...")
    
    # Load the OTF font
    ttfont = TTFont(str(otf_path))
    
    # Create a new UFO font
    ufo = Font()
    
    # Copy basic font info
    ufo.info.familyName = "Source Han Mono"
    ufo.info.styleName = otf_path.stem.split('-')[-1]
    
    # Extract metrics from the OTF
    if 'OS/2' in ttfont:
        os2_table = ttfont['OS/2']
        ufo.info.unitsPerEm = ttfont['head'].unitsPerEm
        ufo.info.ascender = os2_table.sTypoAscender
        ufo.info.descender = os2_table.sTypoDescender
        ufo.info.capHeight = os2_table.sCapHeight if hasattr(os2_table, 'sCapHeight') else None
        ufo.info.xHeight = os2_table.sxHeight if hasattr(os2_table, 'sxHeight') else None
        
        # Set weight value
        weight_map = {
            'ExtraLight': 250,
            'Light': 300,
            'Normal': 350,
            'Regular': 400,
            'Medium': 500,
            'Bold': 700,
            'Heavy': 900
        }
        weight_name = otf_path.stem.split('-')[-1]
        ufo.info.openTypeOS2WeightClass = weight_map.get(weight_name, 400)
    
    # Extract version
    if 'head' in ttfont:
        version = ttfont['head'].fontRevision
        ufo.info.versionMajor = int(version)
        ufo.info.versionMinor = int((version - int(version)) * 1000)
    
    # Note: Full glyph extraction would require more complex CFF parsing
    # For now, we'll save the basic structure
    
    # Save the UFO
    ufo.save(str(ufo_path))
    print(f"Saved UFO to {ufo_path}")
    
    ttfont.close()
    return ufo

def main():
    """Extract UFO files from Source Han Mono OTF fonts."""
    
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    ufo_dir = base_dir / "variable" / "sources" / "ufo"
    ufo_dir.mkdir(parents=True, exist_ok=True)
    
    # Weight directories
    weights = ['ExtraLight', 'Light', 'Normal', 'Regular', 'Medium', 'Bold', 'Heavy']
    
    # Process Japanese variant (non-italic) first
    for weight in weights:
        otf_path = base_dir / weight / "OTC" / f"SourceHanMono-{weight}.otf"
        if otf_path.exists():
            ufo_path = ufo_dir / f"SourceHanMono-{weight}.ufo"
            try:
                otf_to_ufo(otf_path, ufo_path)
            except Exception as e:
                print(f"Error processing {otf_path}: {e}")
        else:
            print(f"Warning: {otf_path} not found")
    
    print("\nUFO extraction complete!")
    print("Note: This is a simplified extraction. For production use,")
    print("consider using specialized tools like otf2ufo or tx2ufo for complete CFF extraction.")

if __name__ == "__main__":
    main()