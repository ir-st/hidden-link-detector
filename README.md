# Hidden Link (Dark Link) Detector - Open Source

🕵️ A Python tool to detect hidden/malicious links on websites that may indicate security compromise.

## Overview

**Hidden links** (暗链) are links injected into a webpage that are invisible to normal users but detectable by scanners. They are often placed by hackers to:
- Boost SEO for malicious sites
- Distribute malware
- Conduct phishing attacks
- Perform blackhat SEO

This tool helps website owners detect such compromises early.

## Features

- 🔍 **CSS Hidden Link Detection**: Detects links hidden via `display:none`, `visibility:hidden`, `opacity:0`, etc.
- 🌐 **External Link Monitoring**: Identifies links to non-whitelisted domains
- 🚫 **Suspicious Content Detection**: Scans for casino, porn, gambling, and other malicious keywords
- 📦 **Iframe & Script Analysis**: Detects unauthorized external iframes and scripts
- 📊 **Risk Scoring**: Assigns risk scores and levels to findings
- 📄 **JSON Reports**: Generates detailed JSON reports for further analysis

## Quick Start

### 1. Install Dependencies

```bash
pip3 install DrissionPage
```

### 2. Configure

Edit `scripts/detect_hidden_links.py` and update:

```python
DEFAULT_TARGET_URL = "https://your-website.com"
DEFAULT_ALLOWED_DOMAINS = ["your-website.com", "www.your-website.com"]
```

Or use command-line arguments:

```bash
python3 scripts/detect_hidden_links.py --url https://your-website.com
```

### 3. Run

```bash
python3 scripts/detect_hidden_links.py
```

## Detection Capabilities

| Technique | Method | Detection |
|-----------|--------|-----------|
| CSS Display | `display:none` | ✅ |
| CSS Visibility | `visibility:hidden` | ✅ |
| Opacity | `opacity:0` | ✅ |
| Off-screen | `position:absolute; left:-9999px` | ✅ |
| Zero Size | `width:0; height:0` | ✅ |
| Tiny Font | `font-size:0px` | ✅ |
| Color Match | `color:white` on white background | ✅ |

## Usage

### Basic Usage

```bash
# Scan default target (configured in script)
python3 scripts/detect_hidden_links.py

# Scan specific URL
python3 scripts/detect_hidden_links.py --url https://example.com

# Specify allowed domains
python3 scripts/detect_hidden_links.py --url https://example.com --domains example.com cdn.example.com

# Custom output directory
python3 scripts/detect_hidden_links.py --output ./my-reports
```

### Automated Monitoring with Cron

```bash
# Run daily at 9:00 AM
0 9 * * * cd /path/to/hidden-link-detector-open-source && python3 scripts/detect_hidden_links.py >> logs/cron.log 2>&1
```

## Risk Scoring

| Finding | Score | Level |
|---------|-------|-------|
| Suspicious keywords | +100 | 🔴 High |
| Hidden link detected | +50 | 🟠 Medium |
| External iframe | +30 | 🟡 Medium |
| External script | +20 | 🟡 Low |
| External link | +10 | 🟢 Info |

### Risk Levels

- **0-49**: ✅ Safe
- **50-199**: ⚠️ Warning
- **200+**: 🚨 Danger

## Output Example

```
🕵️  HIDDEN LINK DETECTION REPORT
======================================================================

📋 Scan Info
   URL: https://target.com
   Time: 2026-03-20_09-00-00
   Total Links: 156

✅ Risk Level: LOW
   Risk Score: 0/1000

🫥 Hidden Links: 0
🌐 External Links: 3
🚫 Suspicious Links: 0
📦 Iframes: 0
📜 External Scripts: 0

✅ No hidden links or suspicious content detected!
```

## Project Structure

```
hidden-link-detector-open-source/
├── SKILL.md                    # Detailed documentation
├── README.md                   # This file
├── LICENSE                     # MIT License
├── scripts/
│   └── detect_hidden_links.py  # Main detection script
└── reports/                    # Generated reports (created on first run)
```

## Requirements

- Python 3.8+
- DrissionPage 4.x
- Chromium browser (auto-downloaded by DrissionPage)

## License

MIT License - See [LICENSE](LICENSE) file for details.

## Contributing

Pull requests are welcome! For major changes, please open an issue first.

## Security

If you discover any security issues, please report them responsibly.
