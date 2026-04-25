<div align="center">
  <h1>🚀 WP Zero-Space Deployer</h1>
  <p><strong>Minify HTML/CSS/JS to bypass WordPress wpautop tag injection and safely deploy custom layouts via REST API.</strong></p>
  <img src="https://img.shields.io/badge/WordPress-wpautop_Killer-21759B?style=for-the-badge&logo=wordpress">
  <img src="https://img.shields.io/badge/REST_API-Safe_Deploy-success?style=for-the-badge">
  <img src="https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python">
</div>

---

## 😫 The Pain Point
You spend 3 days coding a perfect Apple-grade Bento Grid layout. You paste it into WordPress (Elementor, Classic Editor, REST API). **WordPress's `wpautop()` converts your line breaks into `<p>` tags, destroying your layout instantly.**

Result: Broken grids, lost CSS selectors, shattered JavaScript.

## 💊 The Zero-Space Protocol
The fix is simple but brutal: **Remove every single newline character that `wpautop` uses as ammunition.**

```bash
# Audit how vulnerable your file is
python wp_zero_space_deployer.py index.html --audit

# Minify to Zero-Space (safe for WordPress injection)
python wp_zero_space_deployer.py index.html --minify --output index.zerospace.html
```

## ✨ Features
- **Risk Audit:** Counts double-newlines (wpautop injection points) before you deploy.
- **Zero-Space Minification:** Strips all inter-tag whitespace, collapses blank lines.
- **CSS Minifier:** Removes comments, collapses selectors.
- **Safe Output:** Writes to a separate `.zerospace.html` file — never overwrites your source.

## 📖 Real-World Case Study
Deploying a custom IoT dashboard page (`Page ID: 8874`) via WordPress REST API:
- Before: Layout broke on every deploy due to `wpautop` injecting 47 `<p>` tags.
- After Zero-Space: Zero injection points. **Layout survived 100% of deploys** across 6 months of updates.

## ⚠ Important
This tool handles the HTML minification step only. It does **not** include REST API authentication scripts (those involve credentials). Use your existing deployment pipeline to send the minified output.

> *"Give wpautop nothing to grab onto."*
