"""In-memory smoke entry point for particle-fluid runtime v1."""

from __future__ import annotations

import json

from bppv_sim_lab.physics_sandbox.particle_fluid_runtime_v1 import (
    CanalGeometry,
    HeadPoseStep,
    ParticleFluidRuntimeV1Config,
    ParticleFluidState,
    build_multi_canal_particle_fluid_runtime_v1_report,
    build_multiple_canal_bppv_type_inventory_v1_report,
    build_multiple_canal_particle_fluid_episode_v1_report,
    build_particle_fluid_runtime_v1_report,
    build_single_canal_particle_fluid_runtime_v1_report,
)


def run_particle_fluid_runtime_v1_smoke(
    config: ParticleFluidRuntimeV1Config | None = None,
    geometry: CanalGeometry | None = None,
    timeline: tuple[HeadPoseStep, ...] | None = None,
    initial_state: ParticleFluidState | None = None,
) -> dict[str, object]:
    """Return a deterministic nonclinical particle-fluid report without file I/O."""

    return build_particle_fluid_runtime_v1_report(
        config=config,
        geometry=geometry,
        timeline=timeline,
        initial_state=initial_state,
    ).as_dict()


def run_multi_canal_particle_fluid_runtime_v1_smoke(
    particle_count: int = 64,
) -> dict[str, object]:
    """Return a compact deterministic multi-canal educational scenario report."""

    return build_multi_canal_particle_fluid_runtime_v1_report(particle_count=particle_count)


def run_multiple_canal_bppv_type_inventory_v1_smoke() -> dict[str, object]:
    """Return source-anchored multiple-canal BPPV type candidates."""

    return build_multiple_canal_bppv_type_inventory_v1_report()


def run_multiple_canal_particle_fluid_episode_v1_smoke(
    scenario_key: str = "same_labyrinth_posterior_horizontal",
    particle_count: int = 64,
) -> dict[str, object]:
    """Return a deterministic supported p0 multiple-canal educational episode."""

    return build_multiple_canal_particle_fluid_episode_v1_report(
        scenario_key=scenario_key,
        particle_count=particle_count,
    )


def run_single_canal_particle_fluid_runtime_v1_smoke(
    canal_id: str = "posterior",
    particle_count: int = 64,
) -> dict[str, object]:
    """Return a deterministic isolated posterior or horizontal educational report."""

    return build_single_canal_particle_fluid_runtime_v1_report(
        canal_id=canal_id,
        particle_count=particle_count,
    )


def main() -> int:
    """Print the particle-fluid report for manual local inspection."""

    print(json.dumps(run_particle_fluid_runtime_v1_smoke(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
