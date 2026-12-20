# Physical Tactile UI Physics & Token Reference

## 1. Zero-Asset Procedural Material Grain (`feTurbulence`)

```css
.tactile-chassis {
  position: relative;
  isolation: isolate;
}
.tactile-chassis::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  opacity: var(--grain-opacity, 0.03);
  mix-blend-mode: var(--grain-blend, multiply);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  background-size: 180px 180px;
}
```

## 2. Three-Plane Optical Surface Primitives

### Plane `+1`: Elevated Soft-Key / Pressable Control
```css
:root { --ease-tactile: cubic-bezier(0.23, 1, 0.32, 1); }

.tactile-key {
  border-radius: var(--radius-key, 9px);
  border: 1px solid var(--key-seam);
  background: linear-gradient(180deg, var(--key-top) 0%, var(--key-bottom) 100%);
  box-shadow:
    inset 0 1px 0 var(--key-specular),
    inset 0 -1.5px 0 var(--key-bevel-bottom),
    0 1px 2px var(--shadow-contact),
    0 4px 10px -2px var(--shadow-ambient);
  touch-action: manipulation;
  font-variant-numeric: tabular-nums;
  transition: transform 115ms var(--ease-tactile), box-shadow 115ms var(--ease-tactile), background 115ms var(--ease-tactile);
}
.tactile-key:hover:not(:disabled) {
  background: linear-gradient(180deg, var(--key-top-hover) 0%, var(--key-bottom-hover) 100%);
  box-shadow:
    inset 0 1px 0 var(--key-specular-hover),
    inset 0 -1.5px 0 var(--key-bevel-bottom),
    0 1.5px 3px var(--shadow-contact),
    0 6px 14px -3px var(--shadow-ambient);
}
.tactile-key:active:not(:disabled),
.tactile-key[aria-pressed="true"] {
  transform: translateY(1.5px) scale(0.985);
  background: linear-gradient(180deg, var(--key-bottom) 0%, var(--key-pressed) 100%);
  box-shadow:
    inset 0 1.5px 3px var(--shadow-inset-press),
    inset 0 0 0 1px var(--key-seam),
    0 0.5px 1px var(--shadow-contact);
}
.tactile-key:focus-visible {
  outline: 2px solid var(--accent-focus);
  outline-offset: 2px;
}
```

### Plane `-1`: Recessed Instrument Well
```css
.tactile-well {
  background: var(--well-bg);
  border-radius: var(--radius-well, 10px);
  border: 1px solid var(--well-seam);
  box-shadow:
    inset 0 1.5px 3.5px var(--well-shadow-top),
    inset 0 0.5px 1px var(--well-shadow-tight),
    0 1px 0 var(--well-lip-bottom);
}
```

### Surgical 7px Recessed Jewel LED
```css
.hw-led {
  width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0;
  background: radial-gradient(circle at 35% 30%, #ffffff 0%, var(--led-color) 42%, var(--led-edge) 100%);
  box-shadow:
    inset 0 0.5px 1px rgba(0, 0, 0, 0.35),
    0 0 0 1.5px var(--led-bezel),
    0 0 6px 0 var(--led-halo);
}
```

> Surface hues, contrast and typography MUST come from the project's `DESIGN.md` and visual reference.
> Map the well, chassis and key to that project's semantic surface tokens.
> Derive the shadow tints and highlights from those surfaces.
> Verify text, focus and pressed-state contrast in the rendered UI.
> Reuse the physics, never a previous project's palette or recycled defaults.
