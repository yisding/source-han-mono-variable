#!/usr/bin/env python3
"""Verify that variable font matches static fonts at master weight points."""

from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import RecordingPen
import tempfile

def compare_at_master_weights():
    """Compare variable font at master weights with static fonts."""
    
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
    
    test_glyphs = ['A', 'a', 'g', '0', '8', 'dollar', 'period', 'space']
    
    print("="*70)
    print("VERIFYING VARIABLE FONT AT MASTER WEIGHT POINTS")
    print("="*70)
    print("\nThis test verifies that the variable font, when instantiated at")
    print("the exact weight values of the master fonts, produces identical outlines.")
    
    overall_stats = {
        'total_tests': 0,
        'perfect_matches': 0,
        'width_matches': 0,
        'outline_mismatches': []
    }
    
    for weight_name, weight_value in weights:
        static_path = ttf_dir / f"SourceHanMono-{weight_name}.ttf"
        if not static_path.exists():
            print(f"\n⚠ Skipping {weight_name}: static font not found")
            continue
        
        print(f"\n{'='*70}")
        print(f"Testing {weight_name} (weight={weight_value})")
        print(f"{'='*70}")
        
        # Load static font
        static_font = TTFont(str(static_path))
        
        # Create instance of variable font at this weight
        with tempfile.NamedTemporaryFile(suffix='.ttf', delete=False) as tmp:
            # Copy variable font to temp file
            variable_font = TTFont(str(variable_font_path))
            variable_font.save(tmp.name)
            variable_font.close()
            
            # Instantiate at specific weight
            instance = TTFont(tmp.name)
            instantiateVariableFont(instance, {'wght': float(weight_value)})
        
        # Now compare the fonts
        matches = 0
        mismatches = 0
        width_matches = 0
        
        for glyph_name in test_glyphs:
            overall_stats['total_tests'] += 1
            
            if glyph_name not in static_font.getGlyphOrder():
                print(f"  ⚠ {glyph_name}: Not in static font")
                continue
            
            if glyph_name not in instance.getGlyphOrder():
                print(f"  ⚠ {glyph_name}: Not in variable instance")
                continue
            
            # Compare advance widths
            static_width = static_font['hmtx'].metrics[glyph_name][0]
            instance_width = instance['hmtx'].metrics[glyph_name][0]
            
            if static_width == instance_width:
                width_matches += 1
                overall_stats['width_matches'] += 1
            
            # Compare outlines
            static_pen = RecordingPen()
            static_glyph = static_font.getGlyphSet()[glyph_name]
            static_glyph.draw(static_pen)
            
            instance_pen = RecordingPen()
            instance_glyph = instance.getGlyphSet()[glyph_name]
            instance_glyph.draw(instance_pen)
            
            # Check if outlines match
            if static_pen.value == instance_pen.value:
                matches += 1
                overall_stats['perfect_matches'] += 1
                print(f"  ✓ {glyph_name}: Perfect match (width: {static_width})")
            else:
                mismatches += 1
                outline_diff = len(static_pen.value) - len(instance_pen.value)
                overall_stats['outline_mismatches'].append({
                    'weight': weight_name,
                    'glyph': glyph_name,
                    'cmd_diff': outline_diff
                })
                print(f"  ✗ {glyph_name}: Outline mismatch (commands: {len(static_pen.value)} vs {len(instance_pen.value)}, width: {static_width} vs {instance_width})")
        
        print(f"\nSummary for {weight_name}:")
        print(f"  Perfect matches: {matches}/{len(test_glyphs)}")
        print(f"  Width matches: {width_matches}/{len(test_glyphs)}")
        
        static_font.close()
        instance.close()
        
        # Clean up temp file
        Path(tmp.name).unlink(missing_ok=True)
    
    # Overall summary
    print(f"\n{'='*70}")
    print("OVERALL SUMMARY")
    print(f"{'='*70}")
    print(f"Total tests: {overall_stats['total_tests']}")
    print(f"Perfect outline matches: {overall_stats['perfect_matches']} ({overall_stats['perfect_matches']/overall_stats['total_tests']*100:.1f}%)")
    print(f"Width matches: {overall_stats['width_matches']} ({overall_stats['width_matches']/overall_stats['total_tests']*100:.1f}%)")
    
    if overall_stats['outline_mismatches']:
        print(f"\nOutline mismatches ({len(overall_stats['outline_mismatches'])}):")
        for mismatch in overall_stats['outline_mismatches'][:10]:
            print(f"  - {mismatch['weight']}/{mismatch['glyph']}: {mismatch['cmd_diff']} command difference")
    
    print(f"\n{'='*70}")
    if overall_stats['perfect_matches'] == overall_stats['total_tests']:
        print("✅ PERFECT! Variable font exactly matches static fonts at all master weights.")
    elif overall_stats['width_matches'] == overall_stats['total_tests']:
        print("⚠️  All widths match but some outline differences detected.")
        print("   This is likely due to rounding in the conversion process.")
    else:
        print("❌ Significant differences detected. Further investigation needed.")
    print(f"{'='*70}")

if __name__ == "__main__":
    compare_at_master_weights()