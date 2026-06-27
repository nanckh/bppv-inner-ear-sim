"""In-memory smoke entry point for the symbolic no-patient physics sandbox."""

from __future__ import annotations

import json

from bppv_sim_lab.physics_sandbox.contracts import NoPatientPhysicsSandboxConfig
from bppv_sim_lab.physics_sandbox.sandbox import build_no_patient_physics_sandbox_report


def run_no_patient_physics_sandbox_smoke(
    config: NoPatientPhysicsSandboxConfig | None = None,
) -> dict[str, object]:
    """Return a deterministic nonclinical smoke report without writing artifacts."""

    return build_no_patient_physics_sandbox_report(config).as_dict()


def main() -> int:
    """Print the smoke report for manual local inspection."""

    print(json.dumps(run_no_patient_physics_sandbox_smoke(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
