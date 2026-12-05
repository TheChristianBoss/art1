# CG Art Studio — Quality Program

Baseline: Animation Preview 18.92. Feature freeze: refine existing functionality; no new user-facing tools, formats, or modules during this phase.

## Quality priorities

| Area | Benchmark | Acceptance criteria |
|---|---|---|
| Brush input | ibisPaint, Krita, MyPaint | Consistent pressure, tilt, spacing, stabilization and endpoints; reference stroke tests at multiple event rates |
| Raster and compositing | Krita, ibisPaint | Pixel-reference tests for blending, alpha, antialiasing, clipping, masks and undo |
| Selection and vector | Inkscape, Krita | Clean contours, accurate transforms, predictable feathering and cancellation |
| Timeline | FlipaClip, Pencil2D, OpenToonz | Correct frame timing, smooth scrubbing, reliable onion skins and audio sync |
| Rigging and deformation | Blender, Live2D | Stable constraints, weights, interpolation, no discontinuities on reference rigs |
| 3D posing and scenes | Blender, Clip Studio Paint | Correct lighting, depth, joint transforms, materials and camera behavior |
| Performance | All | Record repeatable latency, RAM, frame time and export measurements before/after |
| Reliability | All | No regressions, safe save/reopen, crash recovery, Windows device validation |
| Interface | ibisPaint, FlipaClip | Fewer clicks, consistent controls, usable keyboard/tablet workflows |

## Quality Preview 01 (2026-12-04)

Brush stabilization uses elapsed time while retaining the 16 ms reference response. Duplicate final samples are suppressed, distinct subpixel endpoints retained, and input validated. Seven CPU-only tests passed. Native Windows/GPU/tablet behavior remains unverified. No new user-facing features or dependencies. Source package is retained separately because it contains assets not cleared for public redistribution.

## Asset sources — candidates, not imported yet

- MyPaint official brushes: https://github.com/mypaint/mypaint-brushes — raw settings CC0/public domain; inspect per-file notices for previews. Existing source has 196 .myb files.
- David Revoy Krita 2023 bundle: https://www.davidrevoy.com/article953/krita-brushes-2023-01-bundle — 38 presets, CC0; demonstration artwork separate CC BY. Convert only compatible settings/tips and verify behavior.
- Vasco Alexander Basque GIMP brush collection: https://github.com/vascoalexander/gimp-brush-collection — declared CC0; candidate raw tips for existing brush engine.
- David Revoy Krita 4 extras: https://www.davidrevoy.com/article742/krita-4-extras-brush-presets-pack — CC BY 4.0; attribution required.
- Poly Haven: https://polyhaven.com/license — CC0 textures, HDRIs, models.
- ambientCG: https://docs.ambientcg.com/license/ — CC0 textures and materials.
- Google Fonts: https://github.com/google/fonts — check each font's license and reserved names.

For each asset record author, original URL, version or commit, file hash, license, attribution, compatibility, and test result. Quarantine unknown/noncommercial/no-redistribution assets. Do not copy proprietary software or brushes, private VRoid models, or unreleased source packages into this public repository. No automatic conversion parity claims. GPL code is not imported into proprietary code without an explicit compatible licensing decision.

## Release gates

No feature expansion. Every quality change must have a reproducible test, baseline comparison where possible, regression check, and known limitations. Do not claim competitor parity without comparable measurements and real artist/device testing.
