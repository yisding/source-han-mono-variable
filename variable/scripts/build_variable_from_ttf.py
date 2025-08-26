#!/usr/bin/env python3
"""Build variable font from TTF masters using fonttools varLib."""

import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor, InstanceDescriptor, AxisDescriptor
from fontTools import varLib

def create_designspace_for_ttf(ttf_dir, designspace_path):
    """Create a designspace file for TTF masters."""
    
    # Create DesignSpace document
    doc = DesignSpaceDocument()
    
    # Add weight axis
    weight_axis = AxisDescriptor()
    weight_axis.name = "Weight"
    weight_axis.tag = "wght"
    weight_axis.minimum = 250
    weight_axis.default = 400
    weight_axis.maximum = 900
    
    # Add axis mapping for better interpolation
    weight_axis.map = [
        (250, 250),   # ExtraLight
        (300, 300),   # Light
        (350, 350),   # Normal
        (400, 400),   # Regular
        (500, 500),   # Medium
        (700, 700),   # Bold
        (900, 900),   # Heavy
    ]
    
    doc.addAxis(weight_axis)
    
    # Define weight mappings
    weights = [
        ('ExtraLight', 250),
        ('Light', 300),
        ('Normal', 350),
        ('Regular', 400),
        ('Medium', 500),
        ('Bold', 700),
        ('Heavy', 900)
    ]
    
    # Add sources (masters)
    for weight_name, weight_value in weights:
        ttf_path = ttf_dir / f"SourceHanMono-{weight_name}.ttf"
        
        if ttf_path.exists():
            source = SourceDescriptor()
            source.filename = str(ttf_path.absolute())
            source.familyName = "Source Han Mono"
            source.styleName = weight_name
            
            # Set location on weight axis
            source.location = {"Weight": weight_value}
            
            # Set Regular as the base/default master
            if weight_name == "Regular":
                source.copyLib = True
                source.copyInfo = True
                source.copyGroups = True
                source.copyFeatures = True
                
            doc.addSource(source)
            print(f"  Added source: {weight_name} at weight {weight_value}")
    
    # Add instances (named points on axes)
    for weight_name, weight_value in weights:
        instance = InstanceDescriptor()
        instance.familyName = "Source Han Mono"
        instance.styleName = weight_name
        instance.location = {"Weight": weight_value}
        instance.filename = f"instance_ufo/SourceHanMono-{weight_name}.ufo"
        
        # Add style map for proper font naming
        if weight_name == "Regular":
            instance.styleMapFamilyName = "Source Han Mono"
            instance.styleMapStyleName = "regular"
        elif weight_name == "Bold":
            instance.styleMapFamilyName = "Source Han Mono"
            instance.styleMapStyleName = "bold"
        
        doc.addInstance(instance)
    
    # Save designspace
    doc.write(str(designspace_path))
    print(f"  Saved designspace to {designspace_path}")
    
    return doc

def build_variable_font(designspace_path, output_path):
    """Build variable font using fonttools varLib."""
    
    print("\nBuilding variable font with fonttools.varLib...")
    
    try:
        # Load designspace
        designspace = DesignSpaceDocument.fromfile(str(designspace_path))
        
        # Build the variable font
        result = varLib.build(designspace)
        if isinstance(result, tuple):
            vf_font = result[0]
        else:
            vf_font = result
        
        # Save the variable font
        vf_font.save(str(output_path))
        
        print(f"✓ Variable font built successfully: {output_path}")
        
        # Verify the result
        vf = TTFont(str(output_path))
        if 'fvar' in vf:
            print(f"\n✓ Font has variation table (fvar) with {len(vf['fvar'].axes)} axis:")
            for axis in vf['fvar'].axes:
                print(f"    - {axis.axisTag}: min={axis.minValue}, default={axis.defaultValue}, max={axis.maxValue}")
            
            # Check instances
            if 'fvar' in vf and hasattr(vf['fvar'], 'instances'):
                print(f"\n  Named instances: {len(vf['fvar'].instances)}")
                for inst in vf['fvar'].instances:
                    coords = inst.coordinates
                    print(f"    - Weight {coords.get('wght', 'N/A')}")
        
        # Check glyph count
        if 'maxp' in vf:
            print(f"\n  Total glyphs: {vf['maxp'].numGlyphs}")
        
        # Check file size
        file_size = output_path.stat().st_size / (1024 * 1024)
        print(f"  File size: {file_size:.2f} MB")
        
        vf.close()
        return True
        
    except Exception as e:
        print(f"✗ Error building variable font: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Build variable font from TTF masters."""
    
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    ttf_dir = base_dir / "variable" / "sources" / "ttf_quadratic"
    designspace_dir = base_dir / "variable" / "sources" / "designspace"
    build_dir = base_dir / "variable" / "build" / "variable"
    
    designspace_dir.mkdir(parents=True, exist_ok=True)
    build_dir.mkdir(parents=True, exist_ok=True)
    
    # Create designspace
    print("Creating designspace file for TTF masters...")
    designspace_path = designspace_dir / "SourceHanMono-TTF.designspace"
    create_designspace_for_ttf(ttf_dir, designspace_path)
    
    # Build variable font
    output_path = build_dir / "SourceHanMono-VF.ttf"
    success = build_variable_font(designspace_path, output_path)
    
    if success:
        print("\n✓ Variable font generation complete!")
        print(f"  Output: {output_path}")
        print("\nNext steps:")
        print("  1. Test the font in a font viewer or browser")
        print("  2. Add optical size axis if needed")
        print("  3. Build variants for other languages (SC, TC, K, HC)")
        print("  4. Generate WOFF2 for web use")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)