# Alternate Reality Content Engine

This repository contains a playful content generation engine that produces witty, casual posts under 280 characters. It supports multiple content styles, including timeline-breaking headlines, diary snippets, and global event recaps.

## Features

- **Template-driven posts** with randomized elements to keep each preview fresh.
- **Strict character limits** tailored for micro-posting platforms (never above 280 characters).
- **Tone assurance** that keeps every update breezy and witty.
- **Command line preview** utility for quick generation without writing code.

## Requirements

- Python 3.10+
- `pytest` (only needed when running the test suite)

## Running the CLI preview

Generate sample content directly from the command line:

```bash
python -m alt_reality.cli --category diary --count 3
```

Available categories: `breaking`, `update`, `diary`, `global`.

## Running the test suite

```bash
pytest
```
