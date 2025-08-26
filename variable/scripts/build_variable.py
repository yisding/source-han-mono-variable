#!/usr/bin/env python3
"""Build variable font from existing OTF masters."""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor, InstanceDescriptor, AxisDescriptor
from fontTools.varLib import build as build_variable
from fontTools.cu2qu.ufo import fonts_to_quadratic
import tempfile

def extract_font_info(otf_path):
    """Extract basic info from OTF font."""
    ttfont = TTFont(str(otf_path))
    info = {}
    
    if 'OS/2' in ttfont:
        info['weight'] = ttfont['OS/2'].usWeightClass
    
    if 'name' in ttfont:
        for record in ttfont['name'].names:
            if record.nameID == 1:  # Family name
                info['family'] = str(record.string, 'utf-8', errors='ignore').strip()
            elif record.nameID == 2:  # Style name  
                info['style'] = str(record.string, 'utf-8', errors='ignore').strip()
                
    ttfont.close()
    return info

def create_designspace(base_dir):
    """Create a designspace file for variable font generation."""
    
    # Create DesignSpace document
    doc = DesignSpaceDocument()
    
    # Add weight axis
    weight_axis = AxisDescriptor()
    weight_axis.name = "Weight"
    weight_axis.tag = "wght"
    weight_axis.minimum = 250
    weight_axis.default = 400
    weight_axis.maximum = 900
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
        otf_path = base_dir / weight_name / "OTC" / f"SourceHanMono-{weight_name}.otf"
        
        if otf_path.exists():
            source = SourceDescriptor()
            source.filename = str(otf_path.absolute())
            source.familyName = "Source Han Mono"
            source.styleName = weight_name
            
            # Set location on weight axis
            source.location = {"Weight": weight_value}
            
            # Set as default for Regular weight
            if weight_name == "Regular":
                source.copyLib = True
                source.copyInfo = True
                source.copyGroups = True
                source.copyFeatures = True
                
            doc.addSource(source)
            print(f"Added source: {weight_name} at weight {weight_value}")
    
    # Add instances (named points on axes)
    for weight_name, weight_value in weights:
        instance = InstanceDescriptor()
        instance.familyName = "Source Han Mono"
        instance.styleName = weight_name
        instance.location = {"Weight": weight_value}
        instance.filename = f"instance_ufo/SourceHanMono-{weight_name}.ufo"
        doc.addInstance(instance)
    
    return doc

def main():
    """Build variable font from OTF masters."""
    
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    designspace_dir = base_dir / "variable" / "sources" / "designspace"
    build_dir = base_dir / "variable" / "build" / "variable"
    
    designspace_dir.mkdir(parents=True, exist_ok=True)
    build_dir.mkdir(parents=True, exist_ok=True)
    
    # Create designspace
    print("Creating designspace file...")
    doc = create_designspace(base_dir)
    
    # Save designspace
    designspace_path = designspace_dir / "SourceHanMono.designspace"
    doc.write(str(designspace_path))
    print(f"Saved designspace to {designspace_path}")
    
    # Build variable font using fontmake
    print("\nBuilding variable font with fontmake...")
    output_path = build_dir / "SourceHanMono-VF.ttf"
    
    cmd = [
        sys.executable, "-m", "fontmake",
        "-m", str(designspace_path),
        "-o", "variable",
        "--output-path", str(output_path),
        "--verbose", "ERROR"
    ]
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ Variable font built successfully: {output_path}")
            
            # Check the resulting font
            vf = TTFont(str(output_path))
            if 'fvar' in vf:
                print(f"  Font has variation table (fvar) with {len(vf['fvar'].axes)} axis")
                for axis in vf['fvar'].axes:
                    print(f"    - {axis.axisTag}: min={axis.minValue}, default={axis.defaultValue}, max={axis.maxValue}")
            vf.close()
        else:
            print(f"✗ Error building variable font:")
            print(result.stdout)
            print(result.stderr)
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    print("\nNote: This approach attempts to build directly from OTF masters.")
    print("For better results, consider converting to UFO format first or using")
    print("the original source files if available.")

if __name__ == "__main__":
    main()