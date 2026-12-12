"""
The Language Lab — cinematic atrium environment builder.

Run inside Unreal Editor 5.5:
  Tools → Execute Python Script → Content/Python/build_language_lab_environment.py

Creates /Game/Maps/LVL_LanguageLab_Atrium with:
  - Sky Atmosphere + volumetric clouds + exponential height fog
  - Directional sun + skylight + cinematic warm interior key/fill/rim
  - Large atrium volume (floor / walls / glass / ceiling ribs)
  - Learning pods (tables + soft benches)
  - Post-process volume (cinematic grade, Lumen-friendly)
  - Player start + orbit camera actors
"""

from __future__ import annotations

from typing import Optional, Tuple

import unreal

MAP_PATH = "/Game/Maps/LVL_LanguageLab_Atrium"
MAP_NAME = "LVL_LanguageLab_Atrium"

# Warm academic palette (linear-ish RGB used by UE color)
WARM_SUN = unreal.LinearColor(1.0, 0.92, 0.82, 1.0)
WARM_KEY = unreal.LinearColor(1.0, 0.88, 0.72, 1.0)
COOL_FILL = unreal.LinearColor(0.55, 0.72, 0.95, 1.0)
RIM_GOLD = unreal.LinearColor(1.0, 0.78, 0.45, 1.0)
FLOOR_TINT = unreal.LinearColor(0.22, 0.18, 0.14, 1.0)
WALL_TINT = unreal.LinearColor(0.86, 0.84, 0.80, 1.0)
WOOD_TINT = unreal.LinearColor(0.35, 0.22, 0.12, 1.0)
GLASS_TINT = unreal.LinearColor(0.55, 0.75, 0.85, 0.15)


def _editor_actor_subsystem():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _level_subsystem():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def _asset_tools():
    return unreal.AssetToolsHelpers.get_asset_tools()


def ensure_directories() -> None:
    for path in (
        "/Game/Maps",
        "/Game/Environment",
        "/Game/Environment/Meshes",
        "/Game/Materials",
        "/Game/Materials/Master",
        "/Game/FX",
        "/Game/Blueprints",
    ):
        if not unreal.EditorAssetLibrary.does_directory_exist(path):
            unreal.EditorAssetLibrary.make_directory(path)


def create_or_open_map() -> None:
    level_sub = _level_subsystem()
    if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
        level_sub.load_level(MAP_PATH)
        unreal.log(f"[LanguageLab] Opened existing map: {MAP_PATH}")
        return

    # New blank level, then save as project map
    level_sub.new_level(MAP_PATH)
    unreal.log(f"[LanguageLab] Created map: {MAP_PATH}")


def clear_generated_actors() -> None:
    """Remove actors tagged from a previous script run."""
    eas = _editor_actor_subsystem()
    for actor in eas.get_all_level_actors():
        tags = [str(t) for t in actor.tags]
        if "LL_Generated" in tags:
            eas.destroy_actor(actor)


def spawn(
    class_path: str,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    label: Optional[str] = None,
) -> unreal.Actor:
    eas = _editor_actor_subsystem()
    actor_class = unreal.load_class(None, class_path)
    if actor_class is None:
        raise RuntimeError(f"Could not load class: {class_path}")

    loc = unreal.Vector(*location)
    rot = unreal.Rotator(*rotation)
    actor = eas.spawn_actor_from_class(actor_class, loc, rot)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.tags = [unreal.Name("LL_Generated")]
    if label:
        actor.set_actor_label(label)
    return actor


def to_srgb_color(color: unreal.LinearColor) -> unreal.Color:
    """Convert linear float color to 8-bit sRGB FColor for light components."""
    try:
        return color.to_srgb()
    except Exception:
        return unreal.Color(
            int(max(0.0, min(1.0, color.r)) * 255.0),
            int(max(0.0, min(1.0, color.g)) * 255.0),
            int(max(0.0, min(1.0, color.b)) * 255.0),
            int(max(0.0, min(1.0, color.a)) * 255.0),
        )


def set_light_color(light_comp, color: unreal.LinearColor, intensity: float) -> None:
    light_comp.set_editor_property("intensity", intensity)
    light_comp.set_editor_property("light_color", to_srgb_color(color))


def build_atmosphere() -> None:
    # Directional sun — late afternoon cinematic angle
    sun = spawn(
        "/Script/Engine.DirectionalLight",
        location=(0, 0, 800),
        rotation=(-38.0, -145.0, 0.0),
        label="LL_Sun",
    )
    sun_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if sun_comp:
        set_light_color(sun_comp, WARM_SUN, 12.0)
        sun_comp.set_editor_property("atmosphere_sun_light", True)
        sun_comp.set_editor_property("cast_shadows", True)
        sun_comp.set_editor_property("forward_shading_priority", 1)
        try:
            sun_comp.set_editor_property("atmosphere_sun_light_index", 0)
        except Exception:
            pass

    # Sky atmosphere
    spawn("/Script/Engine.SkyAtmosphere", label="LL_SkyAtmosphere")

    # Volumetric clouds
    spawn("/Script/Engine.VolumetricCloud", label="LL_VolumetricClouds")

    # Skylight (captured after atmosphere exists)
    sky = spawn("/Script/Engine.SkyLight", location=(0, 0, 600), label="LL_SkyLight")
    sky_comp = sky.get_component_by_class(unreal.SkyLightComponent)
    if sky_comp:
        sky_comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        sky_comp.set_editor_property("real_time_capture", True)
        sky_comp.set_editor_property("intensity", 1.15)
        sky_comp.set_editor_property("lower_hemisphere_is_black", False)

    # Height fog for depth
    fog = spawn("/Script/Engine.ExponentialHeightFog", location=(0, 0, 0), label="LL_HeightFog")
    fog_comp = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    if fog_comp:
        fog_comp.set_editor_property("fog_density", 0.012)
        fog_comp.set_editor_property("fog_height_falloff", 0.18)
        fog_comp.set_editor_property(
            "fog_inscattering_color",
            unreal.LinearColor(0.55, 0.62, 0.75, 1.0),
        )
        fog_comp.set_editor_property("volumetric_fog", True)
        fog_comp.set_editor_property("volumetric_fog_scattering_distribution", 0.35)
        fog_comp.set_editor_property("volumetric_fog_extinction_scale", 0.65)

    # Sky sphere / clouds helper via BP if available; otherwise Atmosphere is enough


def build_atrium_shell() -> None:
    """Large open learning atrium from scaled engine cubes (Nanite-ready when swapped)."""
    # Floor slab
    floor = spawn(
        "/Script/Engine.StaticMeshActor",
        location=(0, 0, -20),
        scale=(40.0, 28.0, 0.4),
        label="LL_Floor",
    )
    _assign_cube(floor, FLOOR_TINT)

    # North / South walls
    for y, name in ((-1400, "LL_Wall_South"), (1400, "LL_Wall_North")):
        wall = spawn(
            "/Script/Engine.StaticMeshActor",
            location=(0, y, 450),
            scale=(40.0, 0.35, 9.0),
            label=name,
        )
        _assign_cube(wall, WALL_TINT)

    # East solid wall
    east = spawn(
        "/Script/Engine.StaticMeshActor",
        location=(2000, 0, 450),
        scale=(0.35, 28.0, 9.0),
        label="LL_Wall_East",
    )
    _assign_cube(east, WALL_TINT)

    # West glass curtain wall (slightly translucent tint via material color)
    glass = spawn(
        "/Script/Engine.StaticMeshActor",
        location=(-2000, 0, 450),
        scale=(0.12, 27.5, 8.8),
        label="LL_Glass_West",
    )
    _assign_cube(glass, GLASS_TINT)

    # Ceiling ribs
    for i, x in enumerate(range(-1600, 1800, 400)):
        rib = spawn(
            "/Script/Engine.StaticMeshActor",
            location=(x, 0, 920),
            scale=(0.25, 27.0, 0.35),
            label=f"LL_CeilingRib_{i}",
        )
        _assign_cube(rib, WOOD_TINT)

    # Roof deck
    roof = spawn(
        "/Script/Engine.StaticMeshActor",
        location=(0, 0, 980),
        scale=(41.0, 29.0, 0.25),
        label="LL_Roof",
    )
    _assign_cube(roof, WALL_TINT)

    # Central mezzanine platform
    mezz = spawn(
        "/Script/Engine.StaticMeshActor",
        location=(600, 0, 320),
        scale=(12.0, 10.0, 0.3),
        label="LL_Mezzanine",
    )
    _assign_cube(mezz, WOOD_TINT)

    # Columns
    for idx, (x, y) in enumerate(
        [(-1200, -800), (-1200, 800), (0, -800), (0, 800), (1200, -800), (1200, 800)]
    ):
        col = spawn(
            "/Script/Engine.StaticMeshActor",
            location=(x, y, 450),
            scale=(0.55, 0.55, 9.0),
            label=f"LL_Column_{idx}",
        )
        _assign_cube(col, WOOD_TINT)


def _assign_cube(actor: unreal.Actor, tint: unreal.LinearColor) -> None:
    smc = actor.get_component_by_class(unreal.StaticMeshComponent)
    if not smc:
        return
    cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
    if cube:
        smc.set_static_mesh(cube)
    # Vertex color / override — use a simple unlit-ish colored material instance if present
    try:
        smc.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    except Exception:
        pass


def build_learning_pods() -> None:
    """Soft study pods: table + seating clusters."""
    pod_centers = [
        (-900, -500),
        (-900, 500),
        (-200, -500),
        (-200, 500),
        (900, -400),
        (900, 400),
    ]
    for i, (x, y) in enumerate(pod_centers):
        table = spawn(
            "/Script/Engine.StaticMeshActor",
            location=(x, y, 55),
            scale=(2.2, 1.2, 0.12),
            label=f"LL_PodTable_{i}",
        )
        _assign_cube(table, WOOD_TINT)

        for j, (ox, oy) in enumerate([(-80, -110), (80, -110), (-80, 110), (80, 110)]):
            seat = spawn(
                "/Script/Engine.StaticMeshActor",
                location=(x + ox, y + oy, 28),
                scale=(0.55, 0.55, 0.45),
                label=f"LL_PodSeat_{i}_{j}",
            )
            _assign_cube(seat, unreal.LinearColor(0.18, 0.22, 0.28, 1.0))


def build_interior_lights() -> None:
    # Warm key from glass side
    key = spawn(
        "/Script/Engine.PointLight",
        location=(-1400, 0, 520),
        label="LL_KeyLight",
    )
    key_c = key.get_component_by_class(unreal.PointLightComponent)
    if key_c:
        set_light_color(key_c, WARM_KEY, 18.0)
        key_c.set_editor_property("attenuation_radius", 3200.0)
        key_c.set_editor_property("source_radius", 40.0)
        key_c.set_editor_property("cast_shadows", True)
        key_c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)

    # Cool fill opposite
    fill = spawn(
        "/Script/Engine.PointLight",
        location=(1500, 0, 480),
        label="LL_FillLight",
    )
    fill_c = fill.get_component_by_class(unreal.PointLightComponent)
    if fill_c:
        set_light_color(fill_c, COOL_FILL, 8.0)
        fill_c.set_editor_property("attenuation_radius", 2800.0)
        fill_c.set_editor_property("cast_shadows", False)
        fill_c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)

    # Gold rim / accent spots over pods
    accents = [(-900, -500), (-900, 500), (-200, -500), (-200, 500), (900, -400), (900, 400)]
    for i, (x, y) in enumerate(accents):
        spot = spawn(
            "/Script/Engine.SpotLight",
            location=(x, y, 780),
            rotation=(-90.0, 0.0, 0.0),
            label=f"LL_PodSpot_{i}",
        )
        sc = spot.get_component_by_class(unreal.SpotLightComponent)
        if sc:
            set_light_color(sc, RIM_GOLD, 22.0)
            sc.set_editor_property("attenuation_radius", 900.0)
            sc.set_editor_property("inner_cone_angle", 22.0)
            sc.set_editor_property("outer_cone_angle", 42.0)
            sc.set_editor_property("cast_shadows", True)
            sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)

    # Soft rectangular ceiling washes
    for i, x in enumerate([-800, 0, 800]):
        rect = spawn(
            "/Script/Engine.RectLight",
            location=(x, 0, 880),
            rotation=(-90.0, 0.0, 0.0),
            label=f"LL_CeilingWash_{i}",
        )
        rc = rect.get_component_by_class(unreal.RectLightComponent)
        if rc:
            set_light_color(rc, WARM_KEY, 6.0)
            rc.set_editor_property("source_width", 600.0)
            rc.set_editor_property("source_height", 180.0)
            rc.set_editor_property("attenuation_radius", 1600.0)
            rc.set_editor_property("barn_door_angle", 45.0)
            rc.set_editor_property("cast_shadows", False)


def build_post_process() -> None:
    pp = spawn("/Script/Engine.PostProcessVolume", location=(0, 0, 400), label="LL_CinematicPP")
    try:
        pp.set_editor_property("unbound", True)
    except Exception:
        try:
            pp.set_editor_property("b_unbound", True)
        except Exception:
            pass

    settings = pp.get_editor_property("settings")

    def set_pp(prop: str, value, override_prop: Optional[str] = None) -> None:
        try:
            settings.set_editor_property(prop, value)
            flag = override_prop or f"override_{prop}"
            try:
                settings.set_editor_property(flag, True)
            except Exception:
                pass
        except Exception:
            pass

    # Exposure & tone
    set_pp("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
    set_pp("auto_exposure_min_brightness", 0.4)
    set_pp("auto_exposure_max_brightness", 1.8)
    set_pp("auto_exposure_bias", 0.15)

    # Color grade — soft academic warmth
    set_pp("color_saturation", unreal.Vector4(1.0, 1.0, 1.0, 1.05))
    set_pp("color_contrast", unreal.Vector4(1.0, 1.0, 1.0, 1.08))
    set_pp("color_gamma", unreal.Vector4(1.0, 1.0, 1.0, 1.0))
    set_pp("color_gain", unreal.Vector4(1.02, 0.99, 0.94, 1.0))
    set_pp("color_offset", unreal.Vector4(0.0, 0.0, 0.01, 0.0))

    # Bloom / vignette
    set_pp("bloom_method", unreal.BloomMethod.BM_SOG)
    set_pp("bloom_intensity", 0.35)
    set_pp("bloom_threshold", -1.0)
    set_pp("vignette_intensity", 0.28)

    # Ambient occlusion
    set_pp("ambient_occlusion_intensity", 0.55)
    set_pp("ambient_occlusion_radius", 180.0)

    # Motion blur subtle
    set_pp("motion_blur_amount", 0.25)

    # Temperature
    set_pp("white_temp", 5450.0)
    set_pp("white_tint", 0.05)

    pp.set_editor_property("settings", settings)
    pp.set_editor_property("priority", 1.0)
    pp.set_editor_property("blend_weight", 1.0)


def build_gameplay_anchors() -> None:
    spawn(
        "/Script/Engine.PlayerStart",
        location=(-1500, 0, 110),
        rotation=(0.0, 0.0, 0.0),
        label="LL_PlayerStart",
    )
    cam = spawn(
        "/Script/Engine.CameraActor",
        location=(-1700, -900, 420),
        rotation=(-12.0, 28.0, 0.0),
        label="LL_HeroCamera",
    )
    # Look toward atrium center
    _ = cam


def save_map() -> None:
    level_sub = _level_subsystem()
    level_sub.save_current_level()
    unreal.EditorAssetLibrary.save_directory("/Game/Maps", only_if_is_dirty=False, recursive=True)
    unreal.log(f"[LanguageLab] Saved {MAP_PATH}")


def main() -> None:
    unreal.log("[LanguageLab] Building cinematic atrium environment…")
    ensure_directories()
    create_or_open_map()
    clear_generated_actors()
    build_atmosphere()
    build_atrium_shell()
    build_learning_pods()
    build_interior_lights()
    build_post_process()
    build_gameplay_anchors()
    save_map()
    unreal.log("[LanguageLab] Done. Switch viewport to Lit / Lumen and press Play (Alt+P).")
    unreal.log("[LanguageLab] Tip: replace BasicShapes cubes with Nanite meshes under Content/Environment.")


if __name__ == "__main__":
    main()
