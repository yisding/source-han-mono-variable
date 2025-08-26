#!/usr/bin/env python3
"""Test variable font instantiation at different weights."""

import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
sys.path.append(str(Path(__file__).parent))
from compare_glyphs import GlyphComparator

def test_weight_instantiation():
    """Test instantiation at each master weight."""
    
    base_dir = Path(__file__).parent.parent.parent
    variable_font_path = base_dir / "variable" / "build" / "variable" / "SourceHanMono-VF.ttf"
    ttf_dir = base_dir / "variable" / "sources" / "ttf_quadratic"
    
    weights = [
        ('ExtraLight', 250),
        ('Light', 300),
        ('Normal', 350),
        ('Regular', 400),
        ('Medium', 500),
        ('Bold', 700),
        ('Heavy', 900)
    ]
    
    test_glyphs = ['A', 'a', '0', 'dollar', 'percent']
    
    print("="*70)
    print("Testing Variable Font Instantiation at Master Weights")
    print("="*70)
    
    # Load variable font once
    vf = TTFont(str(variable_font_path))
    
    # Check if it's actually variable
    if 'fvar' not in vf:
        print("ERROR: Font is not variable!")
        return
    
    print(f"\nVariable font axes:")
    for axis in vf['fvar'].axes:
        print(f"  {axis.axisTag}: min={axis.minValue}, default={axis.defaultValue}, max={axis.maxValue}")
    
    print(f"\nVariable font instances:")
    for inst in vf['fvar'].instances:
        print(f"  {inst.subfamilyNameID}: wght={inst.coordinates.get('wght', 'N/A')}")
    
    vf.close()
    
    print("\n" + "="*70)
    print("Comparing at Master Weight Points")
    print("="*70)
    
    for weight_name, weight_value in weights:
        static_path = ttf_dir / f"SourceHanMono-{weight_name}.ttf"
        if not static_path.exists():
            continue
            
        print(f"\n{weight_name} (wght={weight_value}):")
        
        # Method 1: Direct comparison without instantiation (at master points)
        static_font = TTFont(str(static_path))
        variable_font = TTFont(str(variable_font_path))
        
        # Create fresh instance for this weight
        instance = TTFont(str(variable_font_path))
        coordinates = {'wght': float(weight_value)}
        
        # Try to instantiate
        try:
            # This modifies the font in-place
            instantiateVariableFont(instance, coordinates)
            
            # Now compare
            from fontTools.pens.recordingPen import RecordingPen
            
            for glyph_name in test_glyphs:
                if glyph_name not in static_font.getGlyphOrder():
                    continue
                    
                # Get outlines
                static_pen = RecordingPen()
                static_glyph = static_font.getGlyphSet()[glyph_name]
                static_glyph.draw(static_pen)
                
                instance_pen = RecordingPen()
                instance_glyph = instance.getGlyphSet()[glyph_name]
                instance_glyph.draw(instance_pen)
                
                # Compare outline lengths
                static_cmds = len(static_pen.value)
                instance_cmds = len(instance_pen.value)
                
                if static_cmds == instance_cmds and static_pen.value == instance_pen.value:
                    print(f"  ✓ {glyph_name}: Perfect match ({static_cmds} commands)")
                else:
                    # Count differences
                    diffs = 0
                    if static_cmds == instance_cmds:
                        for s_cmd, i_cmd in zip(static_pen.value, instance_pen.value):
                            if s_cmd != i_cmd:
                                diffs += 1
                    else:
                        diffs = abs(static_cmds - instance_cmds)
                    
                    print(f"  ✗ {glyph_name}: {diffs} differences ({static_cmds} vs {instance_cmds} commands)")
                    
                    # Show first difference
                    if static_cmds == instance_cmds:
                        for i, (s_cmd, i_cmd) in enumerate(zip(static_pen.value, instance_pen.value)):
                            if s_cmd != i_cmd:
                                print(f"      First diff at cmd {i}: {s_cmd[0]} vs {i_cmd[0]}")
                                break
        
        except Exception as e:
            print(f"  Error instantiating at weight {weight_value}: {e}")
        
        finally:
            static_font.close()
            variable_font.close()
            instance.close()
    
    # Test interpolated weights
    print("\n" + "="*70)
    print("Testing Interpolated Weights")
    print("="*70)
    
    interpolated_weights = [275, 450, 600, 800]
    
    for weight_value in interpolated_weights:
        print(f"\nWeight {weight_value} (interpolated):")
        
        instance = TTFont(str(variable_font_path))
        coordinates = {'wght': float(weight_value)}
        
        try:
            instantiateVariableFont(instance, coordinates)
            
            # Just check that we can draw the glyphs
            for glyph_name in test_glyphs[:3]:
                if glyph_name in instance.getGlyphOrder():
                    pen = RecordingPen()
                    glyph = instance.getGlyphSet()[glyph_name]
                    glyph.draw(pen)
                    print(f"  ✓ {glyph_name}: {len(pen.value)} commands")
        
        except Exception as e:
            print(f"  Error: {e}")
        
        finally:
            instance.close()


if __name__ == "__main__":
    test_weight_instantiation()