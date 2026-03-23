#!/usr/bin/env python3
"""
Hidden Link (Dark Link) Detector - Open Source Version
Analyzes webpage for hidden/malicious links that may indicate security compromise

License: MIT
"""

import json
import time
import re
import argparse
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
import sys

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage not installed. Run: pip3 install DrissionPage")
    sys.exit(1)


# ============================================================================
# CONFIGURATION - UPDATE THESE FOR YOUR TARGET
# ============================================================================

# Default target URL (change this to your website)
DEFAULT_TARGET_URL = "https://target.com"

# Allowed/whitelisted domains (links to these domains won't be flagged as external)
DEFAULT_ALLOWED_DOMAINS = ["target.com", "www.target.com"]

# Suspicious keywords to detect in link text and URLs
SUSPICIOUS_KEYWORDS = [
    "casino", "porn", "xxx", "sex", "gambling", "bet", "loan", "credit",
    "pharmacy", "drug", "viagra", "cialis", "cryptocurrency", "bitcoin",
    "investment", "forex", "binary", "mlm", "pyramid", "scam", "hack",
    "crack", "warez", "torrent", "proxy", "vpn", "password"
]

# Timeout settings
TIMEOUT = 30

# Output directory for reports
DEFAULT_OUTPUT_DIR = Path("./reports")

# ============================================================================
# END CONFIGURATION
# ============================================================================


def get_timestamp():
    """Get current timestamp string"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def get_today_str():
    """Get today's date string"""
    return datetime.now().strftime("%Y-%m-%d")


def is_external_link(url, allowed_domains):
    """Check if link is external (not in allowed domains)"""
    if not url or url.startswith(("#", "javascript:", "mailto:", "tel:")):
        return False
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            return False
        domain = parsed.netloc.lower()
        for allowed in allowed_domains:
            if allowed in domain:
                return False
        return True
    except:
        return False


def contains_suspicious_keywords(text, url):
    """Check if text or URL contains suspicious keywords"""
    combined = (text or "") + " " + (url or "")
    combined_lower = combined.lower()
    found = []
    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in combined_lower:
            found.append(keyword)
    return found


def analyze_link_visibility(element, page):
    """Analyze if link is hidden via CSS"""
    visibility_checks = {
        "is_hidden": False,
        "hidden_reasons": [],
        "computed_style": {}
    }
    
    try:
        # Get computed styles via JavaScript
        js_code = """
        (function(el) {
            const style = window.getComputedStyle(el);
            return {
                display: style.display,
                visibility: style.visibility,
                opacity: style.opacity,
                position: style.position,
                left: style.left,
                top: style.top,
                width: style.width,
                height: style.height,
                fontSize: style.fontSize,
                color: style.color,
                backgroundColor: style.backgroundColor,
                zIndex: style.zIndex
            };
        })(arguments[0])
        """
        
        computed = page.run_js(js_code, element)
        visibility_checks["computed_style"] = computed
        
        # Check various hiding methods
        if computed.get("display") == "none":
            visibility_checks["is_hidden"] = True
            visibility_checks["hidden_reasons"].append("display:none")
        
        if computed.get("visibility") == "hidden":
            visibility_checks["is_hidden"] = True
            visibility_checks["hidden_reasons"].append("visibility:hidden")
        
        opacity = computed.get("opacity")
        if opacity and float(opacity) < 0.1:
            visibility_checks["is_hidden"] = True
            visibility_checks["hidden_reasons"].append(f"opacity:{opacity}")
        
        # Check if positioned off-screen
        position = computed.get("position")
        left = computed.get("left", "0")
        top = computed.get("top", "0")
        if position == "absolute":
            if "-" in str(left) or "-" in str(top):
                left_val = int(re.sub(r"[^\d-]", "", str(left) or "0") or 0)
                top_val = int(re.sub(r"[^\d-]", "", str(top) or "0") or 0)
                if left_val < -100 or top_val < -100:
                    visibility_checks["is_hidden"] = True
                    visibility_checks["hidden_reasons"].append(f"off-screen position ({left}, {top})")
        
        # Check zero dimensions
        width = computed.get("width", "auto")
        height = computed.get("height", "auto")
        if width == "0px" or height == "0px":
            visibility_checks["is_hidden"] = True
            visibility_checks["hidden_reasons"].append(f"zero dimension ({width}x{height})")
        
        # Check tiny font
        font_size = computed.get("fontSize", "16px")
        if font_size != "auto":
            size_match = re.search(r"(\d+\.?\d*)", font_size)
            if size_match and float(size_match.group(1)) < 2:
                visibility_checks["is_hidden"] = True
                visibility_checks["hidden_reasons"].append(f"tiny font ({font_size})")
        
        # Check color matching background (invisible text)
        color = computed.get("color", "")
        bg_color = computed.get("backgroundColor", "")
        if color and bg_color and color != "rgba(0, 0, 0, 0)" and bg_color != "rgba(0, 0, 0, 0)":
            # Extract RGB values
            color_vals = re.findall(r"\d+", color)
            bg_vals = re.findall(r"\d+", bg_color)
            if len(color_vals) >= 3 and len(bg_vals) >= 3:
                if (abs(int(color_vals[0]) - int(bg_vals[0])) < 10 and
                    abs(int(color_vals[1]) - int(bg_vals[1])) < 10 and
                    abs(int(color_vals[2]) - int(bg_vals[2])) < 10):
                    visibility_checks["is_hidden"] = True
                    visibility_checks["hidden_reasons"].append(f"color matches background ({color} vs {bg_color})")
        
        # Check suspicious z-index
        z_index = computed.get("zIndex", "auto")
        if z_index != "auto":
            try:
                if int(z_index) < -100 or int(z_index) > 99999:
                    visibility_checks["hidden_reasons"].append(f"suspicious z-index ({z_index})")
            except:
                pass
                
    except Exception as e:
        visibility_checks["error"] = str(e)
    
    return visibility_checks


def detect_hidden_links(target_url, allowed_domains, output_dir):
    """Main detection function"""
    timestamp = get_timestamp()
    today = get_today_str()
    
    result = {
        "url": target_url,
        "timestamp": timestamp,
        "date": today,
        "status": "scanning",
        "total_links": 0,
        "hidden_links": [],
        "external_links": [],
        "suspicious_links": [],
        "iframes": [],
        "scripts_external": [],
        "risk_score": 0,
        "risk_level": "low",
        "report_file": None
    }
    
    print(f"🔍 Starting hidden link detection for {target_url}")
    print(f"⏰ {timestamp}\n")
    
    # Configure browser
    co = ChromiumOptions()
    co.set_argument('--no-sandbox')
    co.set_argument('--disable-setuid-sandbox')
    co.set_argument('--disable-dev-shm-usage')
    co.set_argument('--disable-gpu')
    
    page = None
    try:
        page = ChromiumPage(addr_or_opts=co)
        
        # Navigate to page
        print("📥 Loading page...")
        page.get(target_url, timeout=TIMEOUT)
        time.sleep(3)  # Wait for full render
        
        # Get all links
        print("🔗 Analyzing links...")
        links = page.eles("tag:a")
        result["total_links"] = len(links)
        
        for i, link in enumerate(links):
            try:
                href = link.attr("href") or ""
                text = link.text or ""
                
                link_info = {
                    "index": i,
                    "href": href,
                    "text": text[:100] if text else "",
                    "is_external": is_external_link(href, allowed_domains),
                    "visibility": analyze_link_visibility(link, page),
                    "suspicious_keywords": contains_suspicious_keywords(text, href)
                }
                
                # Check for hidden links
                if link_info["visibility"]["is_hidden"]:
                    result["hidden_links"].append(link_info)
                    result["risk_score"] += 50
                
                # Check for external links
                if link_info["is_external"]:
                    result["external_links"].append(link_info)
                    result["risk_score"] += 10
                
                # Check for suspicious keywords
                if link_info["suspicious_keywords"]:
                    result["suspicious_links"].append(link_info)
                    result["risk_score"] += 100
                    
            except Exception as e:
                print(f"   ⚠️ Error analyzing link {i}: {e}")
        
        # Check for iframes
        print("📦 Checking iframes...")
        iframes = page.eles("tag:iframe")
        for iframe in iframes:
            src = iframe.attr("src") or ""
            result["iframes"].append({
                "src": src,
                "is_external": is_external_link(src, allowed_domains)
            })
            if is_external_link(src, allowed_domains):
                result["risk_score"] += 30
        
        # Check for external scripts
        print("📜 Checking external scripts...")
        scripts = page.eles("tag:script")
        for script in scripts:
            src = script.attr("src") or ""
            if src and is_external_link(src, allowed_domains):
                result["scripts_external"].append(src)
                result["risk_score"] += 20
        
        page.quit()
        
        # Determine risk level
        if result["risk_score"] >= 200:
            result["risk_level"] = "high"
            result["status"] = "danger"
        elif result["risk_score"] >= 50:
            result["risk_level"] = "medium"
            result["status"] = "warning"
        else:
            result["risk_level"] = "low"
            result["status"] = "safe"
        
        # Save report
        output_dir.mkdir(parents=True, exist_ok=True)
        
        report_file = output_dir / f"hidden_link_scan_{today}_{timestamp}.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        result["report_file"] = str(report_file)
        
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)
        if page:
            page.quit()
    
    return result


def print_report(result):
    """Print formatted report to console"""
    print("\n" + "=" * 70)
    print("🕵️  HIDDEN LINK DETECTION REPORT")
    print("=" * 70)
    
    print(f"\n📋 Scan Info")
    print(f"   URL: {result['url']}")
    print(f"   Time: {result['timestamp']}")
    print(f"   Total Links: {result['total_links']}")
    
    # Risk level with emoji
    risk_emojis = {
        "high": "🚨",
        "medium": "⚠️",
        "low": "✅",
        "safe": "✅"
    }
    emoji = risk_emojis.get(result['risk_level'], "❓")
    print(f"\n{emoji} Risk Level: {result['risk_level'].upper()}")
    print(f"   Risk Score: {result['risk_score']}/1000")
    
    # Hidden links
    print(f"\n🫥 Hidden Links: {len(result['hidden_links'])}")
    if result['hidden_links']:
        for link in result['hidden_links'][:5]:  # Show first 5
            reasons = ", ".join(link['visibility']['hidden_reasons'])
            print(f"   • [{link['index']}] {link['href'][:60]}")
            print(f"     Hidden by: {reasons}")
        if len(result['hidden_links']) > 5:
            print(f"   ... and {len(result['hidden_links']) - 5} more")
    
    # External links
    print(f"\n🌐 External Links: {len(result['external_links'])}")
    if result['external_links']:
        for link in result['external_links'][:5]:
            print(f"   • {link['href'][:70]}")
        if len(result['external_links']) > 5:
            print(f"   ... and {len(result['external_links']) - 5} more")
    
    # Suspicious links
    print(f"\n🚫 Suspicious Links: {len(result['suspicious_links'])}")
    if result['suspicious_links']:
        for link in result['suspicious_links']:
            keywords = ", ".join(link['suspicious_keywords'])
            print(f"   • [{link['index']}] Keywords: {keywords}")
            print(f"     URL: {link['href'][:60]}")
    
    # Iframes
    print(f"\n📦 Iframes: {len(result['iframes'])}")
    if result['iframes']:
        for iframe in result['iframes']:
            ext_mark = "🌐" if iframe['is_external'] else "🏠"
            print(f"   {ext_mark} {iframe['src'][:70]}")
    
    # External scripts
    print(f"\n📜 External Scripts: {len(result['scripts_external'])}")
    if result['scripts_external']:
        for src in result['scripts_external']:
            print(f"   🌐 {src[:70]}")
    
    print("\n" + "=" * 70)
    print(f"💾 Full report: {result.get('report_file', 'N/A')}")
    
    if result['status'] == 'safe':
        print("✅ No hidden links or suspicious content detected!")
    elif result['status'] == 'warning':
        print("⚠️  Some suspicious elements found - review recommended")
    elif result['status'] == 'danger':
        print("🚨 HIGH RISK - Potential security compromise detected!")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Hidden Link (Dark Link) Detector - Open Source",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 detect_hidden_links.py
  python3 detect_hidden_links.py --url https://example.com
  python3 detect_hidden_links.py --url https://example.com --output ./my-reports
        """
    )
    
    parser.add_argument(
        "--url", "-u",
        default=DEFAULT_TARGET_URL,
        help=f"Target URL to scan (default: {DEFAULT_TARGET_URL})"
    )
    
    parser.add_argument(
        "--domains", "-d",
        nargs="+",
        default=None,
        help=f"Allowed domains (default: {DEFAULT_ALLOWED_DOMAINS})"
    )
    
    parser.add_argument(
        "--output", "-o",
        default=str(DEFAULT_OUTPUT_DIR),
        help=f"Output directory for reports (default: {DEFAULT_OUTPUT_DIR})"
    )
    
    args = parser.parse_args()
    
    # Use provided domains or defaults
    allowed_domains = args.domains if args.domains else DEFAULT_ALLOWED_DOMAINS
    output_dir = Path(args.output)
    
    # Run detection
    result = detect_hidden_links(args.url, allowed_domains, output_dir)
    print_report(result)
    
    # Exit with appropriate code
    if result['status'] == 'danger':
        sys.exit(2)
    elif result['status'] == 'warning':
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
