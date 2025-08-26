# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is the Source Han Mono font project - an OpenType/CFF Collection (OTC) that includes 70 font instances consisting of seven weights, five languages, and two styles. It's a Pan-CJK version of Source Han Code JP, derived from Source Han Sans and Source Code Pro.

## Repository Structure

The repository contains font source files organized by weight:
- ExtraLight, Light, Normal, Regular, Medium, Bold, Heavy directories
- Each weight directory contains OTC subdirectory with OpenType font files (.otf) and font build source files
- Resources directory with mapping files and character set definitions
- Pre-built font files are included in the repository

## Build Commands

### Requirements
- Adobe Font Development Kit for OpenType (AFDKO) must be installed
- Required tools: `makeotf`, `tx`, `sfntedit`, `otf2otc`

### Building Source OTFs
To build language-specific OTFs, execute in each weight's OTC directory (replace `$dir` with weight name):

```bash
# Simplified Chinese
makeotf -f cidfont.ps.OTC.SC -omitMacNames -ff features.OTC.SC -fi cidfontinfo.OTC.SC -mf ../../FontMenuNameDB -r -nS -cs 25 -ch ../../UniSourceHanMonoCN-UTF32-H -ci ../../SourceHanMono_CN_sequences.txt
tx -cff +S -no_futile cidfont.ps.OTC.SC CFF.OTC.SC
sfntedit -a CFF=CFF.OTC.SC SourceHanMonoSC-$dir.otf

# Traditional Chinese (Taiwan)
makeotf -f cidfont.ps.OTC.TC -omitMacNames -ff features.OTC.TC -fi cidfontinfo.OTC.TC -mf ../../FontMenuNameDB -r -nS -cs 2 -ch ../../UniSourceHanMonoTW-UTF32-H -ci ../../SourceHanMono_TW_sequences.txt
tx -cff +S -no_futile cidfont.ps.OTC.TC CFF.OTC.TC
sfntedit -a CFF=CFF.OTC.TC SourceHanMonoTC-$dir.otf

# Japanese
makeotf -f cidfont.ps.OTC.J -omitMacNames -ff features.OTC.J -fi cidfontinfo.OTC.J -mf ../../FontMenuNameDB -r -nS -cs 1 -ch ../../UniSourceHanMonoJP-UTF32-H -ci ../../SourceHanMono_JP_sequences.txt
tx -cff +S -no_futile cidfont.ps.OTC.J CFF.OTC.J
sfntedit -a CFF=CFF.OTC.J SourceHanMono-$dir.otf

# Korean
makeotf -f cidfont.ps.OTC.K -omitMacNames -ff features.OTC.K -fi cidfontinfo.OTC.K -mf ../../FontMenuNameDB -r -nS -cs 3 -ch ../../UniSourceHanMonoKR-UTF32-H -ci ../../SourceHanMono_KR_sequences.txt
tx -cff +S -no_futile cidfont.ps.OTC.K CFF.OTC.K
sfntedit -a CFF=CFF.OTC.K SourceHanMonoK-$dir.otf
```

### Building the Super OTC
Execute in the root directory to build the complete collection:

```bash
otf2otc -o SourceHanMono.ttc ExtraLight/OTC/SourceHanMono-ExtraLight.otf ExtraLight/OTC/SourceHanMono-ExtraLightIt.otf [... all 70 font files ...]
```

Full command lines are available in COMMANDS.txt.

## Key Files

- **COMMANDS.txt**: Complete build commands for all font variants
- **FontMenuNameDB**: Font menu name database used during build
- **UniSourceHanMono*-UTF32-H**: Character mapping files for each language
- **SourceHanMono_*_sequences*.txt**: Character sequence files for each language
- **Resources/**: Contains mapping files, character lists, and CMap resources