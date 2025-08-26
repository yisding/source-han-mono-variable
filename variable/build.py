#!/usr/bin/env python3
"""
Complete build script for Source Han Mono Variable Font.

This script automates the entire process of converting Source Han Mono
from static OTF fonts to a variable font with a weight axis.

Requirements:
- Python 3.8+
- fonttools, otf2ttf, fontmake (install via: uv pip install -r requirements.txt)
- Source OTF files in the weight directories

Usage:
    python build.py [--language LANG] [--output-dir DIR]
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor, InstanceDescriptor, AxisDescriptor
from fontTools import varLib

class VariableFontBuilder:
    """Build variable fonts from Source Han Mono OTF sources."""
    
    def __init__(self, base_dir=None, language='J'):
        """Initialize the builder.
        
        Args:
            base_dir: Base directory containing weight folders
            language: Language variant (J, SC, TC, K, HC)
        """
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent.parent
        self.language = language
        self.variable_dir = self.base_dir / "variable"
        self.ttf_dir = self.variable_dir / "sources" / "ttf_quadratic"
        self.designspace_dir = self.variable_dir / "sources" / "designspace"
        self.build_dir = self.variable_dir / "build" / "variable"
        
        # Weight definitions
        self.weights = [
            ('ExtraLight', 250),
            ('Light', 300),
            ('Normal', 350),
            ('Regular', 400),
            ('Medium', 500),
            ('Bold', 700),
            ('Heavy', 900)
        ]
        
        # Language prefixes
        self.lang_prefixes = {
            'J': 'SourceHanMono',
            'SC': 'SourceHanMonoSC',
            'TC': 'SourceHanMonoTC',
            'K': 'SourceHanMonoK',
            'HC': 'SourceHanMonoHC'
        }
    
    def setup_directories(self):
        """Create necessary directories."""
        print("Setting up directories...")
        self.ttf_dir.mkdir(parents=True, exist_ok=True)
        self.designspace_dir.mkdir(parents=True, exist_ok=True)
        self.build_dir.mkdir(parents=True, exist_ok=True)
    
    def convert_otf_to_ttf(self):
        """Convert CFF OTF fonts to TrueType TTF fonts."""
        print(f"\nConverting OTF to TTF for language: {self.language}")
        
        prefix = self.lang_prefixes[self.language]
        converted_count = 0
        
        for weight_name, _ in self.weights:
            otf_path = self.base_dir / weight_name / "OTC" / f"{prefix}-{weight_name}.otf"
            ttf_path = self.ttf_dir / f"{prefix}-{weight_name}.ttf"
            
            if not otf_path.exists():
                print(f"  ! Warning: {otf_path.name} not found")
                continue
            
            print(f"  Converting {otf_path.name}...")
            
            # Use otf2ttf for conversion
            cmd = ['otf2ttf', str(otf_path), '-o', str(ttf_path), '--overwrite']
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"    ✓ Saved to {ttf_path.name}")
                    converted_count += 1
                else:
                    print(f"    ✗ Error: {result.stderr}")
            except Exception as e:
                print(f"    ✗ Exception: {e}")
        
        print(f"  Converted {converted_count}/{len(self.weights)} fonts")
        return converted_count > 0
    
    def create_designspace(self):
        """Create designspace file for variable font generation."""
        print(f"\nCreating designspace for {self.language}...")
        
        prefix = self.lang_prefixes[self.language]
        doc = DesignSpaceDocument()
        
        # Add weight axis
        weight_axis = AxisDescriptor()
        weight_axis.name = "Weight"
        weight_axis.tag = "wght"
        weight_axis.minimum = 250
        weight_axis.default = 400
        weight_axis.maximum = 900
        
        # Add axis mapping
        weight_axis.map = [(w[1], w[1]) for w in self.weights]
        doc.addAxis(weight_axis)
        
        # Add sources (masters)
        sources_added = 0
        for weight_name, weight_value in self.weights:
            ttf_path = self.ttf_dir / f"{prefix}-{weight_name}.ttf"
            
            if ttf_path.exists():
                source = SourceDescriptor()
                source.filename = str(ttf_path.absolute())
                source.familyName = prefix
                source.styleName = weight_name
                source.location = {"Weight": weight_value}
                
                # Set Regular as default
                if weight_name == "Regular":
                    source.copyLib = True
                    source.copyInfo = True
                    source.copyGroups = True
                    source.copyFeatures = True
                
                doc.addSource(source)
                sources_added += 1
                print(f"  Added source: {weight_name} at weight {weight_value}")
        
        # Add instances
        for weight_name, weight_value in self.weights:
            instance = InstanceDescriptor()
            instance.familyName = prefix
            instance.styleName = weight_name
            instance.location = {"Weight": weight_value}
            instance.filename = f"instance_ufo/{prefix}-{weight_name}.ufo"
            
            # Style mapping for Regular and Bold
            if weight_name == "Regular":
                instance.styleMapFamilyName = prefix
                instance.styleMapStyleName = "regular"
            elif weight_name == "Bold":
                instance.styleMapFamilyName = prefix
                instance.styleMapStyleName = "bold"
            
            doc.addInstance(instance)
        
        # Save designspace
        designspace_path = self.designspace_dir / f"{prefix}.designspace"
        doc.write(str(designspace_path))
        print(f"  Saved designspace to {designspace_path.name}")
        
        return designspace_path, sources_added
    
    def build_variable_font(self, designspace_path):
        """Build variable font from designspace."""
        print(f"\nBuilding variable font...")
        
        prefix = self.lang_prefixes[self.language]
        output_path = self.build_dir / f"{prefix}-VF.ttf"
        
        try:
            # Load and build
            designspace = DesignSpaceDocument.fromfile(str(designspace_path))
            result = varLib.build(designspace)
            
            # Extract font from result
            if isinstance(result, tuple):
                vf_font = result[0]
            else:
                vf_font = result
            
            # Save variable font
            vf_font.save(str(output_path))
            print(f"  ✓ Variable font saved to {output_path.name}")
            
            # Verify the result
            self.verify_variable_font(output_path)
            
            return output_path
            
        except Exception as e:
            print(f"  ✗ Error building variable font: {e}")
            return None
    
    def verify_variable_font(self, font_path):
        """Verify the generated variable font."""
        print(f"\n  Verifying variable font...")
        
        vf = TTFont(str(font_path))
        
        # Check variation table
        if 'fvar' in vf:
            axes = vf['fvar'].axes
            print(f"    ✓ Font has {len(axes)} variation axis:")
            for axis in axes:
                print(f"      - {axis.axisTag}: min={axis.minValue}, default={axis.defaultValue}, max={axis.maxValue}")
            
            # Check instances
            instances = vf['fvar'].instances if hasattr(vf['fvar'], 'instances') else []
            print(f"    ✓ Font has {len(instances)} named instances")
        else:
            print(f"    ✗ No variation table found!")
        
        # Check glyph count
        if 'maxp' in vf:
            print(f"    ✓ Total glyphs: {vf['maxp'].numGlyphs:,}")
        
        # Check file size
        file_size_mb = font_path.stat().st_size / (1024 * 1024)
        print(f"    ✓ File size: {file_size_mb:.2f} MB")
        
        vf.close()
    
    def generate_woff2(self, ttf_path):
        """Generate WOFF2 version for web use."""
        print(f"\nGenerating WOFF2...")
        
        woff2_path = ttf_path.with_suffix('.woff2')
        
        # Use fonttools to compress to WOFF2
        try:
            font = TTFont(str(ttf_path))
            font.flavor = 'woff2'
            font.save(str(woff2_path))
            font.close()
            
            file_size_mb = woff2_path.stat().st_size / (1024 * 1024)
            print(f"  ✓ WOFF2 saved: {woff2_path.name} ({file_size_mb:.2f} MB)")
            return woff2_path
        except Exception as e:
            print(f"  ✗ Error generating WOFF2: {e}")
            return None
    
    def build(self):
        """Run the complete build process."""
        print("=" * 60)
        print(f"Building Source Han Mono Variable Font")
        print(f"Language: {self.language}")
        print("=" * 60)
        
        # Setup
        self.setup_directories()
        
        # Convert OTF to TTF
        if not self.convert_otf_to_ttf():
            print("\n✗ Failed to convert fonts. Aborting.")
            return False
        
        # Create designspace
        designspace_path, sources = self.create_designspace()
        if sources == 0:
            print("\n✗ No source fonts found. Aborting.")
            return False
        
        # Build variable font
        vf_path = self.build_variable_font(designspace_path)
        if not vf_path:
            print("\n✗ Failed to build variable font.")
            return False
        
        # Generate WOFF2
        self.generate_woff2(vf_path)
        
        print("\n" + "=" * 60)
        print("✓ Build complete!")
        print(f"  Variable font: {vf_path}")
        print(f"  Test page: variable/test_variable_font.html")
        print("=" * 60)
        
        return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Build Source Han Mono Variable Font')
    parser.add_argument(
        '--language', '-l',
        choices=['J', 'SC', 'TC', 'K', 'HC'],
        default='J',
        help='Language variant to build (default: J for Japanese)'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Build all language variants'
    )
    
    args = parser.parse_args()
    
    if args.all:
        # Build all variants
        languages = ['J', 'SC', 'TC', 'K', 'HC']
        success_count = 0
        
        for lang in languages:
            print(f"\n{'#' * 60}")
            print(f"# Building {lang} variant")
            print('#' * 60)
            
            builder = VariableFontBuilder(language=lang)
            if builder.build():
                success_count += 1
        
        print(f"\n{'=' * 60}")
        print(f"Built {success_count}/{len(languages)} variants successfully")
        print('=' * 60)
    else:
        # Build single variant
        builder = VariableFontBuilder(language=args.language)
        success = builder.build()
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()