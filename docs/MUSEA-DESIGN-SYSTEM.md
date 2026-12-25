# MUSEA Gallery — Design System

> Version: 1.0  
> Date: 2026-12-25  
> Scope: Chinese `index.html` and English `en.html`

## 1. Brand idea

**MUSEA is a shared digital art gallery, not a game or a challenge platform.**

The visual reference is a small contemporary art space translated into a mobile interface: quiet, dark, editorial, warm and image-led. The artwork must always be the loudest element.

Brand phrase: **A shared wall of imagination.**

## 2. Signature visual language

- **Canvas:** deep charcoal / warm black, not pure black.
- **Accent:** champagne brass and muted antique gold, used sparingly for focus and navigation.
- **Typography:** native system sans-serif with clear hierarchy; generous line-height for Chinese and English.
- **Signature mark:** the existing nested diamond / compass mark. Keep its geometry; do not replace it casually.
- **Gallery wall:** tightly arranged 9:16 portrait artwork tiles. The close grid is intentional and should remain recognizable.
- **Artwork frame:** very fine warm-metal edge and restrained inner highlight.
- **Image captions:** subtle dark gradient, readable creator name, never a large opaque label.
- **Interaction:** small, quiet transitions. No bouncing, neon glow, loud gradients or game-like badges.

## 3. Colour tokens

| Token | Current value | Use |
|---|---|---|
| `--bg` | `#171513` | Main warm charcoal canvas |
| `--fg` | `#f4f3f1` | Primary text |
| `--mut` | `#9a9079` | Secondary text |
| `--line` | `#3a352c` | Dividers and quiet borders |
| `--card` | `#211e1a` | Raised surfaces |
| `--acc` | `#baa16f` | Antique brass |
| `--acc2` | `#e8c571` | Highlight gold |

Do not add a third bright accent colour without an explicit design reason.

## 4. Layout rules

- Mobile-first; preserve the current bottom navigation and current tab positions.
- Artwork remains 9:16 portrait.
- Keep the three-column gallery wall unless a documented usability test proves it should change.
- Avoid adding a large marketing hero that pushes artwork below the fold.
- Keep the header compact and the MUSEA mark visible.
- The viewer should prioritize the artwork; prompt and controls remain secondary overlays.
- Chinese and English pages must have matching structure and visual behavior.

## 5. Interaction and accessibility

- Keep touch targets comfortably tappable.
- Use a visible gold focus ring for keyboard navigation.
- Respect `prefers-reduced-motion`.
- Desktop hover effects must not be required to understand or use the interface.
- Text must remain readable over artwork; preserve the bottom caption gradient.
- Avoid animation that interferes with image viewing, dragging or scrolling.

## 6. What was refined in this pass

The current refinement is intentionally subtle and preserves layout:

1. Added a soft warm radial light to the charcoal canvas.
2. Added a quiet warm tint to the header and a subtle glow to the existing diamond mark.
3. Added a fine metallic inner edge to each artwork tile.
4. Improved the creator caption gradient, contrast and legibility.
5. Added a restrained desktop-only image hover treatment.
6. Added a small gold indicator to the active bottom-navigation tab.
7. Added visible keyboard focus styling and reduced-motion support.
8. Kept all major geometry, tab positions, upload steps and gallery behavior unchanged.
9. Updated the service-worker cache key to `musea-v5`.

## 7. Do not do

- Do not turn the product into daily prompts, contests, challenges, points, likes, rankings or leaderboards.
- Do not make the interface look like a gaming dashboard, crypto dashboard or generic SaaS admin panel.
- Do not use bright neon gradients, glass cards everywhere, excessive rounded pills or emoji-heavy labels.
- Do not place decorative imagery over the actual artwork.
- Do not add stock images as substitutes for member-created artwork.
- Do not alter 9:16 crop/upload rules just for visual effect.
- Do not change the tab structure or upload workflow without a user-approved product reason.

## 8. Review checklist for future design changes

- Does the artwork remain the visual focus?
- Does the change reinforce the dark charcoal + champagne-brass identity?
- Is the change equally implemented in Chinese and English?
- Does it preserve the current mobile layout and touch usability?
- Is the change useful rather than merely decorative?
- Does it respect reduced motion and keyboard focus?
- Has the PWA cache key been bumped if HTML/CSS/JS changed?
- Have validation, deployment and a real mobile check been completed?

## 9. Onboarding / getting-started dialog

- The four onboarding steps share one layout: a reserved top action row, progress label, four-part progress track, title, body/form, then stacked actions.
- The Skip control must never overlap the eyebrow, progress number or title; keep it in a dedicated top-right area with a comfortable touch target.
- Dialog content scrolls independently when the keyboard is open or the viewport is short; primary and secondary actions remain full-width and consistently spaced.
- Test narrow widths (320–360 px), standard mobile widths (390 px), short landscape-height viewports, long English labels, and safe-area insets.
- Keep the Chinese and English step count, field order, button hierarchy and responsive behavior identical.
