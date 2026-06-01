# AI 古风诗词绘画助手

Source: http://127.0.0.1:5173/

To create a video from this capture, use the `website-to-hyperframes` skill.

## What's in This Capture

| File | Contents |
|------|----------|
| `screenshots/contact-sheet.jpg` | **View this first.** All scroll screenshots in labeled grid — see the entire page at a glance |
| `screenshots/scroll-*.png` | Individual viewport screenshots if you need detail on a specific section. |
| `extracted/tokens.json` | Design tokens: 20 colors, 3 fonts, 2 headings, 0 CTAs |
| `extracted/design-styles.json` | Computed styles from live DOM: typography hierarchy, button/card/nav styles, spacing scale, border-radius, box shadows. Primary data source for DESIGN.md. |
| `extracted/asset-descriptions.md` | One-line description of every downloaded asset. Read this for asset selection — only open individual files for safe-zone checking. |
| `extracted/visible-text.txt` | Page text in DOM order, prefixed with HTML tag (`[h1]`, `[p]`, `[a]`). Use as context — rephrase freely. |
| `assets/contact-sheet.jpg` | All downloaded images in one labeled grid. |
| `assets/svgs/contact-sheet.jpg` | SVGs rendered as thumbnails in labeled grid |
| `assets/` | Individual downloaded images, SVGs, and font files. |

## Brand Summary

- **Colors**: #FAF9F7 (bg-light), #1F1914 (surface-dark), #5C5045 (neutral), #FFFFFF (bg-light), #C68A3C (accent), #927758 (neutral), #3C2C1D (accent), #1C1917 (surface-dark), #17110C (accent), #453B32 (neutral)
- **Fonts**: PingFang SC (400,500), Arial (400), Noto Serif SC (500,600,700)
