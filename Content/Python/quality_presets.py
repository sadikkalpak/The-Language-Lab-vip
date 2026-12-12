"""
Console quality presets for The Language Lab viewport / PIE.

Usage in editor Output Log:
  py import quality_presets; quality_presets.apply_cinematic()
  py import quality_presets; quality_presets.apply_playable()
"""

from __future__ import annotations

import unreal


def _exec(cmd: str) -> None:
    unreal.SystemLibrary.execute_console_command(None, cmd)


def apply_cinematic() -> None:
    """Max visual fidelity for screenshots / MRQ."""
    commands = [
        "sg.ViewDistanceQuality 3",
        "sg.AntiAliasingQuality 3",
        "sg.ShadowQuality 3",
        "sg.PostProcessQuality 3",
        "sg.TextureQuality 3",
        "sg.EffectsQuality 3",
        "sg.FoliageQuality 3",
        "sg.ShadingQuality 3",
        "r.ScreenPercentage 100",
        "r.TSR.History.ScreenPercentage 200",
        "r.Shadow.Virtual.Enable 1",
        "r.Lumen.Reflections.Allow 1",
        "r.Lumen.GlobalIllumination.Allow 1",
        "r.Lumen.TraceMeshSDFs 1",
        "r.VolumetricFog 1",
        "r.MotionBlurQuality 4",
        "r.DepthOfFieldQuality 2",
        "r.BloomQuality 5",
        "r.Tonemapper.Sharpen 0.4",
        "r.Streaming.PoolSize 6000",
    ]
    for c in commands:
        _exec(c)
    unreal.log("[LanguageLab] Applied CINEMATIC quality preset.")


def apply_playable() -> None:
    """Balanced quality for interactive walkthrough."""
    commands = [
        "sg.ViewDistanceQuality 3",
        "sg.AntiAliasingQuality 3",
        "sg.ShadowQuality 3",
        "sg.PostProcessQuality 3",
        "sg.TextureQuality 3",
        "sg.EffectsQuality 2",
        "sg.FoliageQuality 2",
        "sg.ShadingQuality 3",
        "r.ScreenPercentage 85",
        "r.TSR.History.ScreenPercentage 100",
        "r.Shadow.Virtual.Enable 1",
        "r.Lumen.Reflections.Allow 1",
        "r.Lumen.GlobalIllumination.Allow 1",
        "r.MotionBlurQuality 2",
        "r.Streaming.PoolSize 3000",
    ]
    for c in commands:
        _exec(c)
    unreal.log("[LanguageLab] Applied PLAYABLE quality preset.")
