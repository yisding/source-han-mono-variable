#!/usr/bin/env python3
"""
Compare glyphs between static OTF/TTF fonts and variable font instances.

This tool extracts and compares glyph outlines to verify that the variable
font correctly reproduces the original static font shapes at specific weights.
"""

import sys
import json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.misc.transform import Identity
import math

class GlyphComparator:
    """Compare glyphs between static and variable fonts."""
    
    def __init__(self, static_font_path, variable_font_path, weight_value=None):
        """Initialize comparator with font paths.
        
        Args:
            static_font_path: Path to static font
            variable_font_path: Path to variable font
            weight_value: Weight value to instantiate variable font at
        """
        self.static_font = TTFont(str(static_font_path))
        self.variable_font = TTFont(str(variable_font_path))
        self.weight_value = weight_value
        
        # Get instantiated variable font if weight specified
        if weight_value is not None:
            self.variable_instance = self._instantiate_variable_font(weight_value)
        else:
            self.variable_instance = self.variable_font
    
    def _instantiate_variable_font(self, weight_value):
        """Create an instance of the variable font at specific weight."""
        # Create a copy to instantiate
        instance = TTFont(self.variable_font.reader.file.name)
        
        # Instantiate at specific weight
        coordinates = {'wght': weight_value}
        instantiateVariableFont(instance, coordinates)
        
        return instance
    
    def get_glyph_outline(self, font, glyph_name):
        """Get glyph outline as recording."""
        if glyph_name not in font.getGlyphOrder():
            return None
        
        glyph_set = font.getGlyphSet()
        pen = RecordingPen()
        
        try:
            glyph = glyph_set[glyph_name]
            glyph.draw(pen)
            return pen.value
        except Exception as e:
            print(f"Error getting outline for {glyph_name}: {e}")
            return None
    
    def get_glyph_stats(self, font, glyph_name):
        """Get statistical measurements of a glyph."""
        if glyph_name not in font.getGlyphOrder():
            return None
        
        glyph_set = font.getGlyphSet()
        stats_pen = StatisticsPen(glyphset=glyph_set)
        
        try:
            glyph = glyph_set[glyph_name]
            glyph.draw(stats_pen)
            
            return {
                'area': stats_pen.area,
                'bounds': stats_pen.bounds,
                'mean_x': stats_pen.meanX,
                'mean_y': stats_pen.meanY,
                'stddev_x': stats_pen.stddevX,
                'stddev_y': stats_pen.stddevY,
                'correlation': stats_pen.correlation
            }
        except Exception:
            return None
    
    def compare_glyph_outlines(self, glyph_name):
        """Compare outlines between static and variable font."""
        static_outline = self.get_glyph_outline(self.static_font, glyph_name)
        variable_outline = self.get_glyph_outline(self.variable_instance, glyph_name)
        
        if static_outline is None or variable_outline is None:
            return None
        
        # Compare outline commands
        if len(static_outline) != len(variable_outline):
            return {
                'glyph': glyph_name,
                'match': False,
                'reason': f'Different number of outline commands ({len(static_outline)} vs {len(variable_outline)})',
                'static_commands': len(static_outline),
                'variable_commands': len(variable_outline)
            }
        
        # Check if outlines are identical
        differences = []
        for i, (static_cmd, variable_cmd) in enumerate(zip(static_outline, variable_outline)):
            if static_cmd != variable_cmd:
                # Check if it's just a small numerical difference
                if self._commands_similar(static_cmd, variable_cmd):
                    differences.append({
                        'index': i,
                        'type': 'minor',
                        'static': str(static_cmd),
                        'variable': str(variable_cmd)
                    })
                else:
                    differences.append({
                        'index': i,
                        'type': 'major',
                        'static': str(static_cmd),
                        'variable': str(variable_cmd)
                    })
        
        return {
            'glyph': glyph_name,
            'match': len(differences) == 0,
            'minor_differences': sum(1 for d in differences if d['type'] == 'minor'),
            'major_differences': sum(1 for d in differences if d['type'] == 'major'),
            'total_commands': len(static_outline),
            'differences': differences[:10] if differences else []  # Limit to first 10
        }
    
    def _commands_similar(self, cmd1, cmd2, tolerance=1.0):
        """Check if two commands are similar within tolerance."""
        if cmd1[0] != cmd2[0]:  # Different command types
            return False
        
        if len(cmd1) != len(cmd2):
            return False
        
        # For commands with coordinates, check if they're close
        if len(cmd1) > 1 and isinstance(cmd1[1], (list, tuple)):
            for v1, v2 in zip(cmd1[1], cmd2[1]):
                if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
                    if abs(v1 - v2) > tolerance:
                        return False
                elif v1 != v2:
                    return False
            return True
        
        return cmd1 == cmd2
    
    def compare_glyph_metrics(self, glyph_name):
        """Compare glyph metrics between fonts."""
        static_stats = self.get_glyph_stats(self.static_font, glyph_name)
        variable_stats = self.get_glyph_stats(self.variable_instance, glyph_name)
        
        if static_stats is None or variable_stats is None:
            return None
        
        # Calculate differences
        area_diff = abs(static_stats['area'] - variable_stats['area']) if static_stats['area'] and variable_stats['area'] else 0
        
        # Check bounding box differences
        bounds_diff = 0
        if static_stats['bounds'] and variable_stats['bounds']:
            for s, v in zip(static_stats['bounds'], variable_stats['bounds']):
                if s is not None and v is not None:
                    bounds_diff = max(bounds_diff, abs(s - v))
        
        return {
            'glyph': glyph_name,
            'area_difference': area_diff,
            'bounds_difference': bounds_diff,
            'static_bounds': static_stats['bounds'],
            'variable_bounds': variable_stats['bounds'],
            'metrics_match': area_diff < 10 and bounds_diff < 2
        }
    
    def compare_advance_widths(self):
        """Compare advance widths for all glyphs."""
        differences = []
        
        static_hmtx = self.static_font['hmtx']
        variable_hmtx = self.variable_instance['hmtx']
        
        for glyph_name in self.static_font.getGlyphOrder():
            if glyph_name in static_hmtx.metrics and glyph_name in variable_hmtx.metrics:
                static_width = static_hmtx.metrics[glyph_name][0]
                variable_width = variable_hmtx.metrics[glyph_name][0]
                
                if static_width != variable_width:
                    differences.append({
                        'glyph': glyph_name,
                        'static_width': static_width,
                        'variable_width': variable_width,
                        'difference': abs(static_width - variable_width)
                    })
        
        return differences
    
    def generate_report(self, glyph_names=None):
        """Generate comparison report for specified glyphs."""
        if glyph_names is None:
            # Sample common glyphs
            glyph_names = ['A', 'a', '0', 'space', 'period', 'dollar', 
                          'uni3042', 'uni4E00', 'uniAC00']  # Latin, Hiragana, CJK, Korean
        
        report = {
            'static_font': str(Path(self.static_font.reader.file.name).name),
            'variable_font': str(Path(self.variable_font.reader.file.name).name),
            'weight_value': self.weight_value,
            'glyph_comparisons': [],
            'width_differences': [],
            'summary': {}
        }
        
        # Compare specific glyphs
        for glyph_name in glyph_names:
            outline_comp = self.compare_glyph_outlines(glyph_name)
            metrics_comp = self.compare_glyph_metrics(glyph_name)
            
            if outline_comp:
                report['glyph_comparisons'].append({
                    'glyph': glyph_name,
                    'outline': outline_comp,
                    'metrics': metrics_comp
                })
        
        # Check advance widths
        width_diffs = self.compare_advance_widths()
        report['width_differences'] = width_diffs[:20]  # First 20 differences
        
        # Generate summary
        total_glyphs = len(self.static_font.getGlyphOrder())
        matching_outlines = sum(1 for g in report['glyph_comparisons'] 
                              if g['outline'] and g['outline']['match'])
        
        report['summary'] = {
            'total_glyphs': total_glyphs,
            'glyphs_tested': len(glyph_names),
            'matching_outlines': matching_outlines,
            'width_differences_count': len(width_diffs),
            'max_width_difference': max([d['difference'] for d in width_diffs], default=0)
        }
        
        return report


def main():
    """Main entry point for glyph comparison."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Compare static and variable fonts')
    parser.add_argument('--static', required=True, help='Path to static font')
    parser.add_argument('--variable', required=True, help='Path to variable font')
    parser.add_argument('--weight', type=float, help='Weight value for variable font')
    parser.add_argument('--glyphs', nargs='+', help='Specific glyphs to compare')
    parser.add_argument('--output', help='Output JSON report path')
    
    args = parser.parse_args()
    
    # Create comparator
    comparator = GlyphComparator(args.static, args.variable, args.weight)
    
    # Generate report
    report = comparator.generate_report(args.glyphs)
    
    # Output report
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"Report saved to {args.output}")
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"Font Comparison Report")
    print(f"{'='*60}")
    print(f"Static font: {report['static_font']}")
    print(f"Variable font: {report['variable_font']} @ weight {args.weight}")
    print(f"\nSummary:")
    print(f"  Total glyphs: {report['summary']['total_glyphs']}")
    print(f"  Glyphs tested: {report['summary']['glyphs_tested']}")
    print(f"  Matching outlines: {report['summary']['matching_outlines']}")
    print(f"  Width differences: {report['summary']['width_differences_count']}")
    print(f"  Max width diff: {report['summary']['max_width_difference']}")
    
    # Show glyph details
    print(f"\nGlyph Details:")
    for comp in report['glyph_comparisons']:
        glyph = comp['glyph']
        if comp['outline']:
            status = "✓" if comp['outline']['match'] else "✗"
            minor = comp['outline'].get('minor_differences', 0)
            major = comp['outline'].get('major_differences', 0)
            print(f"  {status} {glyph}: ", end="")
            if comp['outline']['match']:
                print("Perfect match")
            else:
                print(f"{minor} minor, {major} major differences")


if __name__ == "__main__":
    main()