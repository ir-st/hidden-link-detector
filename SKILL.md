---
name: hidden-link-detector-open-source
version: 1.0.0
description: "Detect hidden links (dark links) on websites that may indicate security compromise. Analyzes CSS-hidden links, invisible text, suspicious external links, and embedded iframes/scripts. Open source version."
author: "Open Source Community"
license: "MIT"
---

# Hidden Link (Dark Link) Detector - Open Source

Detects hidden/malicious links on websites that may indicate security compromise.

## What are Hidden Links?

**Hidden links** (暗链) are links injected into a webpage that are:
- Invisible to normal users but detectable by scanners
- Often placed by hackers to boost SEO for malicious sites
- Used for phishing, malware distribution, or blackhat SEO

### Common Hiding Techniques

| Technique | Method | Detection |
|-----------|--------|-----------|
| CSS Display | `display:none` | ✅ Detected |
| CSS Visibility | `visibility:hidden` | ✅ Detected |
| Opacity | `opacity:0` | ✅ Detected |
| Off-screen | `position:absolute; left:-9999px` | ✅ Detected |
| Zero Size | `width:0; height:0` | ✅ Detected |
| Tiny Font | `font-size:0px` | ✅ Detected |
| Color Match | `color:white` on white background | ✅ Detected |

## Installation

### 1. Clone or Download

```bash
git clone <repository-url>
cd hidden-link-detector-open-source
```

### 2. Install Dependencies

```bash
pip3 install DrissionPage
```

### 3. Configure

Edit `scripts/detect_hidden_links.py` and update the configuration:

```python
# Configuration - Update these for your target
target_url = "https://target.com"  # Your website to monitor
allowed_domains = ["target.com", "www.target.com"]  # Whitelisted domains
```

## Quick Start

### Run Detection

```bash
python3 scripts/detect_hidden_links.py
```

### View Reports

```bash
# List all reports
ls -la reports/

# View latest report
cat reports/hidden_link_scan_*.json
```

## Detection Capabilities

### 🔍 What We Detect

1. **CSS Hidden Links**
   - `display:none`, `visibility:hidden`
   - `opacity:0` or very low opacity
   - Off-screen positioning
   - Zero dimensions

2. **Visual Hiding**
   - Text color matching background
   - Extremely small font sizes
   - Suspicious z-index values

3. **Suspicious Content**
   - Links to casino/porn/gambling sites
   - Cryptocurrency scams
   - Pharmaceutical spam
   - MLM/pyramid schemes
   - Keywords: casino, porn, xxx, bitcoin, investment, etc.

4. **External Resources**
   - Unauthorized iframes
   - External scripts (potential XSS)
   - Links to non-whitelisted domains

## Risk Scoring

| Finding | Score | Level |
|---------|-------|-------|
| Suspicious keywords | +100 | 🔴 High |
| Hidden link detected | +50 | 🟠 Medium |
| External iframe | +30 | 🟡 Medium |
| External script | +20 | 🟡 Low |
| External link | +10 | 🟢 Info |

### Risk Levels

- **0-49**: ✅ Safe - No action needed
- **50-199**: ⚠️ Warning - Review recommended
- **200+**: 🚨 Danger - Potential compromise!

## Automated Monitoring

### Setup Daily Scan with Cron

```bash
# Edit crontab
crontab -e

# Add this line for daily scan at 9:00 AM
0 9 * * * cd /path/to/hidden-link-detector-open-source && python3 scripts/detect_hidden_links.py >> logs/cron.log 2>&1
```

### Report Storage

```
reports/
└── hidden_link_scan_YYYY-MM-DD_HH-MM-SS.json
```

## Report Format

### Console Output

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

### JSON Report Structure

```json
{
  "url": "https://target.com",
  "timestamp": "2026-03-20_09-00-00",
  "status": "safe",
  "total_links": 156,
  "hidden_links": [],
  "external_links": [
    {
      "index": 45,
      "href": "https://partner-site.com/",
      "text": "Partner",
      "is_external": true,
      "visibility": { "is_hidden": false, ... },
      "suspicious_keywords": []
    }
  ],
  "suspicious_links": [],
  "iframes": [],
  "scripts_external": [],
  "risk_score": 30,
  "risk_level": "low",
  "report_file": ".../hidden_link_scan_2026-03-20_09-00-00.json"
}
```

## Alert Thresholds

### When to Investigate

**Immediately** if detected:
- Any link with `display:none` or `visibility:hidden`
- Links to casino/porn/gambling sites
- Unauthorized external iframes
- Suspicious keywords in link text

**Within 24 hours** if detected:
- More than 10 external links
- External JavaScript files
- Unusual increase in total link count

## Configuration

### Customizing Suspicious Keywords

Edit the `SUSPICIOUS_KEYWORDS` list in the script:

```python
SUSPICIOUS_KEYWORDS = [
    "casino", "porn", "xxx", "sex", "gambling", "bet", "loan", "credit",
    "pharmacy", "drug", "viagra", "cialis", "cryptocurrency", "bitcoin",
    "investment", "forex", "binary", "mlm", "pyramid", "scam", "hack",
    "crack", "warez", "torrent", "proxy", "vpn", "password", "hack"
]
```

### Adjusting Risk Scores

Modify the scoring logic in `detect_hidden_links()`:

```python
# Check for hidden links
if link_info["visibility"]["is_hidden"]:
    result["hidden_links"].append(link_info)
    result["risk_score"] += 50  # Adjust this value
```

## Troubleshooting

### False Positives

Some legitimate elements may be flagged:
- Dropdown menus (temporarily hidden)
- Tab interfaces (inactive tabs)
- Responsive design elements

Review each finding in context.

### No Links Detected

If scan shows 0 links:
- Check if page loaded correctly
- Verify JavaScript rendering
- Check for anti-bot protection

### High Memory Usage

Browser-based scanning uses memory. For low-resource systems:
- Reduce scan frequency
- Close other applications during scan

## Dependencies

- Python 3.8+
- DrissionPage 4.x
- Chromium browser (auto-downloaded by DrissionPage)

## Limitations

- Requires JavaScript rendering (can't detect server-side only)
- May miss dynamically loaded content after scan
- Cannot detect links in Flash/Silverlight content
- False positives possible for legitimate UI patterns

## License

MIT License - See LICENSE file for details.

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

## Security

If you discover any security issues, please report them responsibly.
