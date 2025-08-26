#!/usr/bin/env python3
"""Run comprehensive comparisons between static and variable fonts."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from compare_glyphs import GlyphComparator
import json

def run_all_weight_comparisons():
    """Compare variable font against all static weight masters."""
    
    base_dir = Path(__file__).parent.parent.parent
    variable_font_path = base_dir / "variable" / "build" / "variable" / "SourceHanMono-VF.ttf"
    ttf_dir = base_dir / "variable" / "sources" / "ttf_quadratic"
    
    # Weight mappings
    weights = [
        ('ExtraLight', 250),
        ('Light', 300),
        ('Normal', 350),
        ('Regular', 400),
        ('Medium', 500),
        ('Bold', 700),
        ('Heavy', 900)
    ]
    
    # Test glyphs - mix of different scripts and complexities
    test_glyphs = [
        # Basic Latin
        'A', 'B', 'C', 'a', 'b', 'c', 'g', 'm', 'w',
        # Numbers and symbols
        '0', '1', '8', 'dollar', 'percent', 'at',
        # Punctuation
        'period', 'comma', 'colon', 'semicolon',
        # Brackets
        'parenleft', 'parenright', 'braceleft', 'braceright',
        # Space
        'space',
        # Common CJK (if they exist)
        'uni3042',  # Hiragana A
        'uni30A2',  # Katakana A  
        'uni4E00',  # CJK Unified Ideograph
        'uniAC00',  # Korean Hangul
    ]
    
    all_reports = []
    summary_data = {
        'variable_font': str(variable_font_path.name),
        'weights_tested': [],
        'overall_stats': {
            'perfect_matches': 0,
            'minor_differences': 0,
            'major_differences': 0,
            'width_mismatches': 0
        }
    }
    
    print("="*70)
    print("COMPREHENSIVE FONT COMPARISON")
    print("="*70)
    
    for weight_name, weight_value in weights:
        static_font_path = ttf_dir / f"SourceHanMono-{weight_name}.ttf"
        
        if not static_font_path.exists():
            print(f"\n⚠ Skipping {weight_name}: static font not found")
            continue
        
        print(f"\n{'='*70}")
        print(f"Comparing {weight_name} (weight={weight_value})")
        print(f"{'='*70}")
        
        # Create comparator
        comparator = GlyphComparator(static_font_path, variable_font_path, weight_value)
        
        # Generate report
        report = comparator.generate_report(test_glyphs)
        report['weight_name'] = weight_name
        report['weight_value'] = weight_value
        
        # Analyze results
        perfect = 0
        minor = 0
        major = 0
        
        for comp in report['glyph_comparisons']:
            if comp['outline']:
                if comp['outline']['match']:
                    perfect += 1
                else:
                    minor += comp['outline'].get('minor_differences', 0)
                    major += comp['outline'].get('major_differences', 0)
        
        # Print weight summary
        print(f"\nResults for {weight_name}:")
        print(f"  Glyphs tested: {len(test_glyphs)}")
        print(f"  Perfect matches: {perfect}/{len(test_glyphs)}")
        print(f"  Minor differences: {minor}")
        print(f"  Major differences: {major}")
        print(f"  Width mismatches: {len(report['width_differences'])}")
        
        # Show sample differences
        if report['width_differences']:
            print(f"\n  Sample width differences:")
            for diff in report['width_differences'][:5]:
                print(f"    {diff['glyph']}: {diff['static_width']} → {diff['variable_width']} (Δ{diff['difference']})")
        
        # Detailed glyph analysis
        print(f"\n  Glyph-by-glyph analysis:")
        for comp in report['glyph_comparisons']:
            if comp['outline']:
                glyph = comp['glyph']
                if comp['outline']['match']:
                    print(f"    ✓ {glyph}: Perfect match")
                else:
                    minor_d = comp['outline'].get('minor_differences', 0)
                    major_d = comp['outline'].get('major_differences', 0)
                    reason = comp['outline'].get('reason', '')
                    print(f"    ✗ {glyph}: {minor_d} minor, {major_d} major diffs {reason}")
        
        # Update overall stats
        summary_data['overall_stats']['perfect_matches'] += perfect
        summary_data['overall_stats']['minor_differences'] += minor
        summary_data['overall_stats']['major_differences'] += major
        summary_data['overall_stats']['width_mismatches'] += len(report['width_differences'])
        
        summary_data['weights_tested'].append({
            'weight_name': weight_name,
            'weight_value': weight_value,
            'perfect_matches': perfect,
            'total_tested': len(test_glyphs),
            'width_mismatches': len(report['width_differences'])
        })
        
        all_reports.append(report)
    
    # Save detailed report
    report_path = base_dir / "variable" / "build" / "comparison_report.json"
    with open(report_path, 'w') as f:
        json.dump({
            'summary': summary_data,
            'detailed_reports': all_reports
        }, f, indent=2)
    
    print(f"\n{'='*70}")
    print("OVERALL SUMMARY")
    print(f"{'='*70}")
    print(f"Variable font: {summary_data['variable_font']}")
    print(f"Weights tested: {len(summary_data['weights_tested'])}")
    print(f"\nAggregate Statistics:")
    print(f"  Total perfect matches: {summary_data['overall_stats']['perfect_matches']}")
    print(f"  Total minor differences: {summary_data['overall_stats']['minor_differences']}")
    print(f"  Total major differences: {summary_data['overall_stats']['major_differences']}")
    print(f"  Total width mismatches: {summary_data['overall_stats']['width_mismatches']}")
    
    # Calculate match percentage
    total_tests = len(test_glyphs) * len(summary_data['weights_tested'])
    match_percentage = (summary_data['overall_stats']['perfect_matches'] / total_tests * 100) if total_tests > 0 else 0
    print(f"\nOverall match rate: {match_percentage:.1f}%")
    
    print(f"\nDetailed report saved to: {report_path}")
    
    return summary_data


if __name__ == "__main__":
    run_all_weight_comparisons()