"""
wp_zero_space_deployer.py
Minifies HTML/CSS/JS to bypass WordPress wpautop tag injection.
Zero-Space Protocol: Remove ALL whitespace that wpautop uses as injection points.

The Problem:
  WordPress's wpautop() function converts double line breaks into <p> tags.
  This silently destroys custom HTML layouts when injected via REST API or Elementor.

The Solution:
  Strip all inter-tag whitespace → WordPress has no newlines to inject into.
"""
import re, sys, json, base64
from pathlib import Path
try:
    import requests
except ImportError:
    requests = None

def minify_html(html: str) -> str:
    """Apply Zero-Space Protocol to HTML."""
    # Remove HTML comments (except IE conditionals)
    html = re.sub(r'<!--(?!\[if).*?-->', '', html, flags=re.DOTALL)
    # Collapse whitespace between tags
    html = re.sub(r'>\s+<', '><', html)
    # Collapse multiple spaces
    html = re.sub(r'  +', ' ', html)
    # Remove leading/trailing whitespace from lines
    lines = [l.strip() for l in html.splitlines()]
    html = ''.join(lines)
    return html

def minify_css(css: str) -> str:
    """Minify inline or external CSS."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.DOTALL)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{}:;,>~+])\s*', r'\1', css)
    return css.strip()

def prepare_payload(html: str, encode: bool = True) -> str:
    """Prepare HTML for safe REST API injection."""
    minified = minify_html(html)
    if encode:
        # Base64 encode to bypass ModSecurity WAF pattern matching
        # Decode on the WordPress side using: base64_decode($content)
        return base64.b64encode(minified.encode('utf-8')).decode('utf-8')
    return minified

def audit_wpautop_risk(html: str) -> dict:
    """Identify characters that wpautop uses to inject <p> tags."""
    double_newlines = len(re.findall(r'\n\n', html))
    single_newlines = len(re.findall(r'\n', html))
    blank_lines = len(re.findall(r'^\s*$', html, re.MULTILINE))
    risk_level = 'HIGH' if double_newlines > 10 else ('MEDIUM' if double_newlines > 0 else 'LOW')
    return {
        'risk_level': risk_level,
        'double_newlines': double_newlines,
        'single_newlines': single_newlines,
        'blank_lines': blank_lines,
        'recommendation': 'Run --minify flag to neutralize all injection points.' if risk_level != 'LOW' else 'File is safe to deploy.'
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python wp_zero_space_deployer.py <file.html> [--audit] [--minify] [--output out.html]")
        sys.exit(1)
    path = Path(sys.argv[1])
    html = path.read_text(encoding='utf-8')
    original_size = len(html)
    if '--audit' in sys.argv:
        result = audit_wpautop_risk(html)
        print(f"\n=== WPAUTOP RISK AUDIT: {path.name} ===")
        print(f"  Risk Level : {result['risk_level']}")
        print(f"  Double newlines (injection points): {result['double_newlines']}")
        print(f"  Recommendation: {result['recommendation']}")
    if '--minify' in sys.argv:
        minified = minify_html(html)
        new_size = len(minified)
        output_path = sys.argv[sys.argv.index('--output') + 1] if '--output' in sys.argv else str(path).replace('.html', '.zerospace.html')
        Path(output_path).write_text(minified, encoding='utf-8')
        print(f"\n=== ZERO-SPACE MINIFICATION ===")
        print(f"  Original : {original_size:,} bytes")
        print(f"  Minified : {new_size:,} bytes ({100*(1-new_size/original_size):.1f}% reduction)")
        print(f"  Saved to : {output_path}")
        risk_after = audit_wpautop_risk(minified)
        print(f"  Risk after minification: {risk_after['risk_level']}")
