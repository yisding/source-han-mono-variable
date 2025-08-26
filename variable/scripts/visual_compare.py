#!/usr/bin/env python3
"""Create visual comparison of static vs variable fonts."""

from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont

def glyph_to_svg_path(font, glyph_name):
    """Convert a glyph to SVG path data."""
    if glyph_name not in font.getGlyphOrder():
        return None
    
    glyph_set = font.getGlyphSet()
    pen = SVGPathPen(glyph_set)
    
    try:
        glyph = glyph_set[glyph_name]
        glyph.draw(pen)
        return pen.getCommands()
    except:
        return None

def create_comparison_html():
    """Create HTML file comparing static and variable fonts."""
    
    base_dir = Path(__file__).parent.parent.parent
    variable_font_path = base_dir / "variable" / "build" / "variable" / "SourceHanMono-VF.ttf"
    ttf_dir = base_dir / "variable" / "sources" / "ttf_quadratic"
    
    weights = [
        ('ExtraLight', 250),
        ('Light', 300),
        ('Regular', 400),
        ('Bold', 700),
        ('Heavy', 900)
    ]
    
    test_glyphs = ['A', 'a', 'g', '0', '8', '@']
    
    html = """<!DOCTYPE html>
<html>
<head>
    <title>Font Comparison: Static vs Variable</title>
    <style>
        body { 
            font-family: -apple-system, sans-serif; 
            padding: 20px;
            background: #f5f5f5;
        }
        h1 { 
            color: #333; 
            border-bottom: 2px solid #0066cc;
            padding-bottom: 10px;
        }
        .weight-section {
            background: white;
            margin: 20px 0;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .glyph-row {
            display: flex;
            gap: 20px;
            margin: 20px 0;
            flex-wrap: wrap;
        }
        .glyph-compare {
            position: relative;
            width: 150px;
            height: 150px;
            border: 1px solid #ddd;
            background: white;
            padding: 10px;
        }
        svg {
            width: 100%;
            height: 100%;
        }
        .static-path {
            fill: none;
            stroke: blue;
            stroke-width: 2;
            opacity: 0.5;
        }
        .variable-path {
            fill: none;
            stroke: red;
            stroke-width: 2;
            opacity: 0.5;
        }
        .label {
            font-size: 12px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .legend {
            display: flex;
            gap: 20px;
            margin: 20px 0;
            font-size: 14px;
        }
        .legend-item {
            display: flex;
            align-items: center;
            gap: 5px;
        }
        .legend-line {
            width: 30px;
            height: 3px;
        }
        .overlay-toggle {
            margin: 10px 0;
        }
        .metrics {
            font-size: 12px;
            color: #666;
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <h1>Font Comparison: Static vs Variable</h1>
    
    <div class="legend">
        <div class="legend-item">
            <div class="legend-line" style="background: blue; opacity: 0.5;"></div>
            <span>Static Font (Original)</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: red; opacity: 0.5;"></div>
            <span>Variable Font (Instantiated)</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: purple;"></div>
            <span>Overlap (Perfect Match)</span>
        </div>
    </div>
"""
    
    for weight_name, weight_value in weights:
        static_path = ttf_dir / f"SourceHanMono-{weight_name}.ttf"
        if not static_path.exists():
            continue
        
        html += f"""
    <div class="weight-section">
        <h2>{weight_name} (weight={weight_value})</h2>
        <div class="glyph-row">
"""
        
        # Load fonts
        static_font = TTFont(str(static_path))
        variable_font = TTFont(str(variable_font_path))
        
        # Get metrics
        units_per_em = static_font['head'].unitsPerEm
        
        for glyph_name in test_glyphs:
            # Get SVG paths
            static_svg = glyph_to_svg_path(static_font, glyph_name)
            variable_svg = glyph_to_svg_path(variable_font, glyph_name)
            
            if static_svg and variable_svg:
                # Get glyph metrics
                static_width = static_font['hmtx'].metrics.get(glyph_name, [0])[0]
                variable_width = variable_font['hmtx'].metrics.get(glyph_name, [0])[0]
                
                html += f"""
            <div class="glyph-compare">
                <div class="label">Glyph: {glyph_name}</div>
                <svg viewBox="0 -200 {units_per_em} {units_per_em}">
                    <g transform="scale(1,-1)">
                        <path class="static-path" d="{static_svg}" />
                        <path class="variable-path" d="{variable_svg}" />
                    </g>
                </svg>
                <div class="metrics">
                    Width: {static_width} / {variable_width}
                    {' ✓' if static_width == variable_width else ' ✗ Δ' + str(abs(static_width - variable_width))}
                </div>
            </div>
"""
        
        html += """
        </div>
    </div>
"""
        
        static_font.close()
        variable_font.close()
    
    html += """
    <script>
        // Toggle overlay mode
        document.querySelectorAll('.glyph-compare').forEach(el => {
            el.addEventListener('click', function() {
                const paths = this.querySelectorAll('path');
                paths.forEach(p => {
                    p.style.opacity = p.style.opacity == '1' ? '0.5' : '1';
                });
            });
        });
    </script>
</body>
</html>
"""
    
    # Save HTML
    output_path = base_dir / "variable" / "visual_comparison.html"
    output_path.write_text(html)
    print(f"Visual comparison saved to: {output_path}")
    
    # Also create a simple metrics comparison
    print("\n" + "="*60)
    print("METRICS COMPARISON SUMMARY")
    print("="*60)
    
    for weight_name, weight_value in weights:
        static_path = ttf_dir / f"SourceHanMono-{weight_name}.ttf"
        if not static_path.exists():
            continue
            
        static_font = TTFont(str(static_path))
        variable_font = TTFont(str(variable_font_path))
        
        # Compare advance widths for common glyphs
        width_matches = 0
        width_mismatches = 0
        
        for glyph in ['A', 'a', '0', 'space', 'period']:
            if glyph in static_font['hmtx'].metrics and glyph in variable_font['hmtx'].metrics:
                static_w = static_font['hmtx'].metrics[glyph][0]
                variable_w = variable_font['hmtx'].metrics[glyph][0]
                if static_w == variable_w:
                    width_matches += 1
                else:
                    width_mismatches += 1
        
        print(f"\n{weight_name}:")
        print(f"  Advance width matches: {width_matches}")
        print(f"  Advance width mismatches: {width_mismatches}")
        
        static_font.close()
        variable_font.close()

if __name__ == "__main__":
    create_comparison_html()