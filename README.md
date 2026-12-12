# The Language Lab

Unreal Engine 5.5 cinematic immersive learning environment (`.uproject`).

Configured for **maximum desktop visual quality**: Lumen GI + reflections, Nanite, Virtual Shadow Maps, TSR, volumetric fog/clouds, and a Python builder that generates a warm atrium study hall.

## Türkçe hızlı başlangıç

1. Epic Games Launcher’dan **UE 5.5** kur.
2. `TheLanguageLab.uproject` dosyasına çift tıkla.
3. Editörde **Tools → Execute Python Script** → `Content/Python/build_language_lab_environment.py` çalıştır.
4. Viewport’u **Lit** yap, `Alt+P` ile dolaş.
5. Maksimum görüntü için Output Log’da: `py import quality_presets; quality_presets.apply_cinematic()`

> Not: Gerçek fotoreal mesh/texture’lar editörde (veya Quixel/Fab’den) eklenir. Bu repo sahneyi üreten yüksek kalite proje iskeleti + builder script’tir; UE’nin kendisi bu bulut ortamında çalışmaz.

## Requirements

- [Unreal Engine 5.5](https://www.unrealengine.com/) (Epic Games Launcher)
- Windows / Linux / macOS desktop GPU with DX12 / Vulkan / Metal
- Python Script Plugin (enabled in the `.uproject`)

> Engine 5.4 also works: open the `.uproject`, choose **Switch Unreal Engine version…**, then select 5.4.

## Open the project

1. Clone this repo.
2. Double-click `TheLanguageLab.uproject` (or right-click → **Generate Visual Studio project files** if you add C++ later).
3. Let the editor create missing folders / shaders on first launch.

## Build the atrium environment

Binary `.umap` / `.uasset` files are not committed (they are created in-editor). Generate the starter level once:

1. In the editor menu: **Tools → Execute Python Script…**
2. Select `Content/Python/build_language_lab_environment.py`
3. Wait for the log: `[LanguageLab] Done…`
4. Map is saved to `/Game/Maps/LVL_LanguageLab_Atrium`
5. Viewport → **Lit**, then **Play** (`Alt+P`)

Re-running the script clears previous `LL_Generated` actors and rebuilds the space.

## Quality presets

In **Output Log** (or Python console):

```text
py import quality_presets; quality_presets.apply_cinematic()
py import quality_presets; quality_presets.apply_playable()
```

| Preset | Use |
|--------|-----|
| `apply_cinematic()` | Screenshots, Movie Render Queue |
| `apply_playable()` | Interactive walkthrough |

## Project layout

```text
TheLanguageLab.uproject
Config/                 # Engine, game, scalability, device profiles
Content/
  Python/               # Environment builder + quality presets
  Maps/                 # Generated levels (after script)
  Environment/Meshes/   # Drop Nanite meshes here
  Materials/Master/     # Master materials / instances
  FX/                   # Niagara / post FX
  Blueprints/
```

## Rendering stack (Config)

| Feature | Setting |
|---------|---------|
| Global illumination | Lumen |
| Reflections | Lumen |
| Shadows | Virtual Shadow Maps |
| Geometry | Nanite enabled |
| Anti-aliasing | TSR |
| Atmosphere | Sky Atmosphere + volumetric clouds + height fog |
| Graphics RHI | DX12 (Windows), Vulkan SM6 (Linux) |
| Default scalability | Epic / Maximum |

## Next upgrades (in editor)

1. Replace BasicShapes cubes with Nanite FBX/USD under `Content/Environment/Meshes`.
2. Author master materials (wood, plaster, glass) in `Content/Materials/Master`.
3. Add an HDRI Backdrop or custom skydome for exterior glass views.
4. Use **Movie Render Queue** with the cinematic preset for final stills/video.
5. Enable Git LFS before committing `.uasset` / `.umap` (see `.gitattributes`).

## License

Project scaffolding for The Language Lab VIP. Engine binaries remain under Epic Games terms.
