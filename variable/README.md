# Source Han Mono Variable Font

This directory contains the variable font version of Source Han Mono with a weight axis.

## Features

- **Weight Axis**: Continuously variable from 250 (ExtraLight) to 900 (Heavy)
- **7 Named Instances**: ExtraLight, Light, Normal, Regular, Medium, Bold, Heavy
- **Format**: TrueType (.ttf) and WOFF2 for web use
- **Size**: ~20MB TTF, ~8MB WOFF2
- **Glyphs**: 65,535 characters supporting CJK languages

## Files

```
variable/
├── build/
│   └── variable/
│       ├── SourceHanMono-VF.ttf      # Variable font file
│       └── SourceHanMono-VF.woff2    # Web-optimized version
├── sources/
│   ├── ttf_quadratic/                # TTF masters with TrueType outlines
│   └── designspace/                  # Designspace files for building
├── scripts/                          # Build scripts
└── test_variable_font.html           # HTML test page
```

## Building from Source

### Prerequisites

1. Install uv (Python package manager)
2. Create and activate virtual environment:
   ```bash
   uv venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   uv pip install -r requirements.txt
   ```

### Build Process

Run the complete build:
```bash
python variable/build.py
```

Build specific language variant:
```bash
python variable/build.py --language SC  # Simplified Chinese
python variable/build.py --language TC  # Traditional Chinese
python variable/build.py --language K   # Korean
python variable/build.py --language HC  # Hong Kong Chinese
```

Build all variants:
```bash
python variable/build.py --all
```

## Testing

Open `test_variable_font.html` in a modern web browser to test the variable font with an interactive weight slider.

## Using in CSS

```css
@font-face {
    font-family: 'Source Han Mono VF';
    src: url('SourceHanMono-VF.woff2') format('woff2-variations'),
         url('SourceHanMono-VF.ttf') format('truetype-variations');
    font-weight: 250 900;
}

/* Use specific weight */
.text {
    font-family: 'Source Han Mono VF', monospace;
    font-variation-settings: 'wght' 400;  /* Regular */
}

/* Animate weight */
.animated {
    font-family: 'Source Han Mono VF', monospace;
    animation: weight-animation 2s infinite alternate;
}

@keyframes weight-animation {
    from { font-variation-settings: 'wght' 250; }
    to { font-variation-settings: 'wght' 900; }
}
```

## Weight Values

| Instance    | Weight Value | CSS font-weight |
|-------------|--------------|-----------------|
| ExtraLight  | 250          | 250             |
| Light       | 300          | 300             |
| Normal      | 350          | 350             |
| Regular     | 400          | normal / 400    |
| Medium      | 500          | 500             |
| Bold        | 700          | bold / 700      |
| Heavy       | 900          | 900             |

## Known Issues

- Some glyphs show incompatibility warnings during build but the font works correctly
- The full Pan-CJK character set results in large file sizes

## Future Enhancements

- Add optical size (opsz) axis for better readability at different sizes
- Optimize file size through subsetting
- Add italic axis for variable slant