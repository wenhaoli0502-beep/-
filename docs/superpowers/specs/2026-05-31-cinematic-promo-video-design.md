# Cinematic Promo Video Design

## Goal

Create a premium 16:9 promotional video for the poetry painting assistant website. The video should feel like an animated film trailer: cinematic, elegant, smooth, and memorable, while clearly showing the product promise of turning classical poetry and visual ideas into AI-assisted artwork.

## Format

- Aspect ratio: 16:9 horizontal
- Target duration: about 35 seconds
- Primary use: class presentation, roadshow, website hero video, and demo showcase
- Output target: MP4 rendered from a HyperFrames composition

## Creative Direction

Use the selected direction: **animated film trailer**.

The film should combine classical Chinese ink aesthetics with AI-era light trails. The visual language should be darker and more cinematic than the current website, with gold title typography, ink texture, blue-green AI energy, layered depth, and camera-like movement.

Avoid a flat product explainer. The product UI should appear as part of the cinematic sequence: input, AI understanding, creation, gallery, and final brand promise.

## Story Arc

1. **Opening: ink opens the world**  
   A black frame is cut open by a brush-like ink stroke. Moonlight, water, mountains, and paper texture appear. A short title moment introduces `AI Poetry Painting`.

2. **Prompt: words become intent**  
   Chinese poetry characters and short prompt phrases drift into a product input field. The camera pushes closer to the interface, making the viewer feel that language is being understood.

3. **Generation: sketch becomes artwork**  
   Hand-drawn linework, AI light paths, and ancient-style painting imagery layer together. This is the main transformation beat, with the smoothest and most spectacular transition.

4. **Product world: creation features unfold**  
   Artwork cards move like film storyboards. The sequence briefly suggests the studio, gallery, learning, and creative history features without slowing into a tutorial.

5. **Final lockup: brand promise**  
   A gold light curtain closes the motion into a clean final frame with the product name and slogan: `让诗词，成为可见的画面`.

## Scene Timing

- 0-5s: cinematic ink opening and title tease
- 5-12s: prompt/input and AI interpretation
- 12-20s: sketch-to-art transformation
- 20-29s: feature and gallery montage
- 29-35s: final brand lockup

## Visual System

Colors:
- Deep cinematic black: `#070706`
- Ink brown-black: `#1b1510`
- Warm gold title: `#e8c37e`
- Paper highlight: `#fff1c6`
- AI cyan light: `#67d8e6`
- Muted jade shadow: `#275c5e`

Typography:
- Main title: serif/Songti-style, high contrast, cinematic weight
- UI/support text: clean sans-serif, compact and readable
- Text should be sparse. Use large moments, not paragraph-heavy captions.

Texture and imagery:
- Use existing project assets from `src/assets/images/` where possible.
- Use `bgc1.jpg` to `bgc4.jpg` as ancient-painting source imagery.
- Use `bgcvideo.mp4` or generated motion layers as atmospheric background if compatible.
- UI screenshots/captured assets from `videos/poem-promo/capture/` may be used as reference or texture, not as a static slideshow.

## Motion Design

Transitions:
- Ink-stroke reveal for the opening
- Light-curtain wipe between major sections
- Layered parallax push-ins for cinematic depth
- Soft blur and glow for AI interpretation beats
- Card/storyboard sweep for gallery montage

Rules:
- Every scene must have entrance animation.
- Multi-scene cuts must use transitions rather than jump cuts.
- Keep final scene clean and readable.
- Use GSAP timelines with deterministic animation values.
- Avoid random timing, infinite loops, and abrupt opacity-only cuts.

## Implementation Shape

Create a HyperFrames project under `videos/cinematic-poem-promo/`.

Expected files:
- `DESIGN.md`: visual identity, palette, typography, constraints
- `index.html`: root HyperFrames composition
- `assets/`: copied or referenced project assets
- `renders/`: final MP4 output

The composition can be built as a single root composition unless a sub-composition is clearly useful for the transformation sequence. The initial implementation should prioritize visual polish and a clean render over excessive modularity.

## Verification

Before delivery:
- Run HyperFrames lint.
- Run HyperFrames inspect or equivalent visual layout check.
- Render a draft MP4 first.
- If draft render succeeds, render a final MP4 at standard or high quality.
- Confirm the output file path and preview URL or local file path.

## Out Of Scope

- No voiceover unless requested later.
- No long explanatory captions.
- No backend/API integration.
- No changes to the website source code are required for this video.
