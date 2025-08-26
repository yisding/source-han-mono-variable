#!/usr/bin/env python3
"""Convert CFF-based OTF fonts to TrueType fonts with quadratic curves."""

import sys
from pathlib import Path
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools import varLib
from cu2qu.pens import Cu2QuPen as Cu2QuPenMain
import cu2qu

def convert_cff_to_truetype(otf_path, ttf_path, tolerance=1.0):
    """Convert a CFF-based OTF to TrueType TTF with quadratic curves."""
    print(f"Converting {otf_path.name} to TrueType...")
    
    try:
        # Load the font
        font = TTFont(str(otf_path))
        
        # Check if it has CFF outlines
        if 'CFF ' not in font and 'CFF2' not in font:
            print(f"  ! No CFF table found, copying as-is")
            font.save(str(ttf_path))
            font.close()
            return True
            
        # Get the CFF table
        cff_table = font['CFF '] if 'CFF ' in font else font['CFF2']
        
        # Create glyf and loca tables
        font['glyf'] = glyf = newTable('glyf')
        font['loca'] = newTable('loca')  
        
        # Get glyph set
        glyphSet = font.getGlyphSet()
        glyphOrder = font.getGlyphOrder()
        
        # Convert each glyph from cubic to quadratic
        for glyphName in glyphOrder:
            glyph = glyphSet[glyphName]
            
            # Create a pen to draw into
            ttPen = TTGlyphPen(glyphSet)
            
            # Use recording pen to capture the CFF outlines
            recordingPen = RecordingPen()
            glyph.drawPoints(recordingPen)
            
            # Convert cubic to quadratic using Cu2QuPen
            cu2quPen = Cu2QuPenMain(ttPen, max_err=tolerance)
            recordingPen.replay(cu2quPen)
            
            # Store the converted glyph
            glyf[glyphName] = ttPen.glyph()
        
        # Remove CFF table
        if 'CFF ' in font:
            del font['CFF ']
        if 'CFF2' in font:
            del font['CFF2']
        if 'VORG' in font:
            del font['VORG']  # CFF-specific table
            
        # Update head table flags
        font['head'].indexToLocFormat = 1  # Use long format
        
        # Recalculate certain tables
        font['maxp'] = maxp = newTable('maxp')
        maxp.tableVersion = 0x00010000  # TrueType version
        maxp.numGlyphs = len(glyphOrder)
        
        # Save the converted font
        font.save(str(ttf_path))
        font.close()
        
        print(f"  ✓ Converted to {ttf_path.name}")
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Convert all Source Han Mono OTF files to TrueType TTF format."""
    
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    ttf_dir = base_dir / "variable" / "sources" / "ttf_converted"
    ttf_dir.mkdir(parents=True, exist_ok=True)
    
    # Weight directories
    weights = ['ExtraLight', 'Light', 'Normal', 'Regular', 'Medium', 'Bold', 'Heavy']
    
    successful_conversions = []
    
    # Process Japanese variant (non-italic) first
    for weight in weights:
        otf_path = base_dir / weight / "OTC" / f"SourceHanMono-{weight}.otf"
        if otf_path.exists():
            ttf_path = ttf_dir / f"SourceHanMono-{weight}.ttf"
            if convert_cff_to_truetype(otf_path, ttf_path):
                successful_conversions.append(weight)
        else:
            print(f"Warning: {otf_path} not found")
    
    print(f"\n✓ Successfully converted {len(successful_conversions)} fonts to TrueType:")
    for weight in successful_conversions:
        print(f"  - {weight}")
    
    if successful_conversions:
        # Check one of the converted fonts
        ttf_path = ttf_dir / f"SourceHanMono-{successful_conversions[0]}.ttf"
        font = TTFont(str(ttf_path))
        if 'glyf' in font:
            print(f"\n✓ Verification: Font has glyf table (TrueType outlines)")
        if 'CFF ' in font or 'CFF2' in font:
            print(f"  ! Warning: Font still has CFF table")
        else:
            print(f"  ✓ CFF table successfully removed")
        font.close()
    
    return len(successful_conversions) > 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)