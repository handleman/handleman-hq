"""047: one source of truth for model routing, the free predicate, and the roles.

Before this module the same knowledge lived in three places — `llms.provider_of`
and `preflight.provider` (routing), `usage.is_free`, `llms._guard` and
`preflight.is_free_model` (the free predicate), and the role list in
`llms.ROLE_MODEL_VARS` / `preflight.ROLE_VARS` / `flow._fallback_key`. The copies
drifted: a role could be known to one consumer and not another.

The operator-facing surface is unchanged: the same `SWARM_*_MODEL` env vars, the
same `.env`. Only the authority moved here. `resolve_models` returns a typed
`Profile` so the dashboard, preflight and the flow can read one object.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

# 055 AC-1: the registry is the source of truth; this alias keeps the old import
# shape for consumers and tests.
from swarm import providers as _providers

PROVIDER_PREFIXES: tuple[tuple[str, str], ...] = _providers.prefixes()


def provider(model: str) -> str:
    """Provider a model id routes to (''/'?' → unknown).

    Bare ids keep today's back-compat route to OpenRouter; 055 T2 turns an
    unknown prefix into a preflight error when no OpenRouter key is configured.
    """
    if not model or model == "?":
        return "unknown"
    resolved = _providers.resolve(model)
    return resolved.name if resolved is not None else "openrouter"


def is_free(model: str) -> bool:
    """Local, `:free`, and `-free` ids never cost money."""
    return (
        model.startswith("ollama/")
        or ":free" in model
        or model.endswith("-free")
        or "contributor-free" in model
    )


@dataclass(frozen=True)
class Role:
    name: str
    model_var: str
    fallback_var: str
    optional: bool = False
    # 061: an optional alias role inherits the first set compat id (and its
    # fallback). This is how an existing v1 `.env` keeps working when v2 asks
    # for an implementer/auditor/escalation model.
    compat: tuple[str, ...] = ()


# The single role table. `optional` means "documented default when unset" (the
# verifier inherits the senior model). 061 adds the v2 aliases; the v1 ids stay
# valid for the rollback release.
ROLES: tuple[Role, ...] = (
    Role("planner", "SWARM_PLANNER_MODEL", "SWARM_PLANNER_FALLBACK_MODEL"),
    Role("coder", "SWARM_CODER_MODEL", "SWARM_CODER_FALLBACK_MODEL"),
    Role("reviewer", "SWARM_REVIEWER_MODEL", "SWARM_REVIEWER_FALLBACK_MODEL"),
    Role("senior", "SWARM_SENIOR_MODEL", "SWARM_SENIOR_FALLBACK_MODEL"),
    Role("verifier", "SWARM_VERIFIER_MODEL", "SWARM_VERIFIER_FALLBACK_MODEL", optional=True),
    # 061 v2 roles: optional aliases over the v1 ids.
    Role(
        "implementer",
        "SWARM_IMPLEMENTER_MODEL",
        "SWARM_IMPLEMENTER_FALLBACK_MODEL",
        optional=True,
        compat=("SWARM_CODER_MODEL",),
    ),
    Role(
        "auditor",
        "SWARM_AUDITOR_MODEL",
        "SWARM_AUDITOR_FALLBACK_MODEL",
        optional=True,
        compat=("SWARM_VERIFIER_MODEL", "SWARM_REVIEWER_MODEL", "SWARM_SENIOR_MODEL"),
    ),
    Role(
        "escalation",
        "SWARM_ESCALATION_MODEL",
        "SWARM_ESCALATION_FALLBACK_MODEL",
        optional=True,
        compat=("SWARM_SENIOR_MODEL",),
    ),
)

# The two shapes consumers already imported (display order preserved).
ROLE_MODEL_VARS: tuple[tuple[str, str], ...] = tuple((r.name, r.model_var) for r in ROLES)
ROLE_VARS: tuple[str, ...] = tuple(r.model_var for r in ROLES if not r.optional)
OPTIONAL_ROLE_VARS: tuple[str, ...] = tuple(r.model_var for r in ROLES if r.optional)
FALLBACK_VARS: tuple[str, ...] = tuple(r.fallback_var for r in ROLES)

# 046 AC-3 / 047 AC-4: one knob per profile. A cloud-sized cap must never
# truncate an on-device step, and a local cap must never let a hung cloud call
# eat the task.
CREW_TIMEOUT_ENV = "SWARM_CREW_TIMEOUT_SECONDS"
LOCAL_CREW_TIMEOUT_ENV = "SWARM_LOCAL_CREW_TIMEOUT_SECONDS"
MECHANICAL_TIMEOUT_ENV = "SWARM_MECHANICAL_CREW_TIMEOUT_SECONDS"
REASONING_TIMEOUT_ENV = "SWARM_REASONING_CREW_TIMEOUT_SECONDS"
CLOUD_CREW_TIMEOUT = 300.0
LOCAL_CREW_TIMEOUT = 900.0
REASONING_CREW_TIMEOUT = 900.0
# 067 AC-4: a reasoning role gets the long cap; mechanical work (coder, QA)
# stays short so a hung cheap call cannot eat the task.
REASONING_ROLES = frozenset(
    {"implementer", "escalation", "auditor", "senior", "verifier", "planner"}
)


@dataclass(frozen=True)
class Model:
    role: str
    model: str
    fallback: str = ""
    provider: str = ""
    free: bool = False


@dataclass(frozen=True)
class Profile:
    models: dict[str, Model] = field(default_factory=dict)
    paid_allowed: bool = False
    # Resolved once from the same env snapshot as the models (047 AC-4).
    local: bool = False
    crew_timeout_seconds: float = CLOUD_CREW_TIMEOUT
    mechanical_timeout_seconds: float = CLOUD_CREW_TIMEOUT
    reasoning_timeout_seconds: float = REASONING_CREW_TIMEOUT

    def crew_timeout(self, role: str = "") -> float:
        """Hard cap for one crew call, by role class (046 AC-3, 067 AC-4)."""
        if role in REASONING_ROLES:
            return self.reasoning_timeout_seconds
        return self.mechanical_timeout_seconds

    def role(self, name: str) -> Model:
        return self.models.get(name, Model(role=name, model=""))

    def primary(self, name: str) -> str:
        return self.role(name).model

    def fallback(self, name: str) -> str:
        return self.role(name).fallback


def _positive_seconds(raw: object) -> float:
    try:
        value = float(str(raw or "").strip())
    except (TypeError, ValueError):
        return 0.0
    return value if value > 0 else 0.0


def resolve_models(env: Mapping[str, str] | None = None) -> Profile:
    """Resolve every role from the environment (the same `.env` as today)."""
    source: Mapping[str, str] = os.environ if env is None else env
    out: dict[str, Model] = {}
    for role in ROLES:
        model = str(source.get(role.model_var, "")).strip()
        for compat_var in role.compat:
            if model:
                break
            model = str(source.get(compat_var, "")).strip()
        if not model and role.name == "verifier":
            model = str(source.get("SWARM_SENIOR_MODEL", "")).strip()
        fallback = str(source.get(role.fallback_var, "")).strip()
        for compat_var in role.compat:
            if fallback:
                break
            fallback = str(source.get(compat_var.replace("_MODEL", "_FALLBACK_MODEL"), "")).strip()
        if not fallback:
            fallback = str(source.get("SWARM_LOCAL_FALLBACK_MODEL", "")).strip()
        out[role.name] = Model(
            role=role.name,
            model=model,
            fallback=fallback,
            provider=provider(model),
            free=is_free(model),
        )
    local = any(
        str(m.model or "").startswith("ollama/")
        or str(m.fallback or "").startswith("ollama/")
        for m in out.values()
    )
    if local:
        mechanical = (
            _positive_seconds(source.get(LOCAL_CREW_TIMEOUT_ENV)) or LOCAL_CREW_TIMEOUT
        )
    else:
        mechanical = _positive_seconds(source.get(CREW_TIMEOUT_ENV)) or CLOUD_CREW_TIMEOUT
    mechanical = (
        _positive_seconds(source.get(MECHANICAL_TIMEOUT_ENV)) or mechanical
    )
    reasoning = _positive_seconds(source.get(REASONING_TIMEOUT_ENV)) or max(
        mechanical, REASONING_CREW_TIMEOUT
    )
    return Profile(
        models=out,
        paid_allowed=str(source.get("SWARM_ALLOW_PAID", "0")).strip() == "1",
        local=local,
        crew_timeout_seconds=mechanical,
        mechanical_timeout_seconds=mechanical,
        reasoning_timeout_seconds=reasoning,
    )


def main() -> int:
    """`python -m swarm.model_config` — the resolved profile the run uses (AC-5)."""
    from pathlib import Path

    try:
        from dotenv import load_dotenv

        load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    except ImportError:
        pass
    profile = resolve_models()
    print(f"{'role':9} {'model':46} {'provider':12} {'cost':5} fallback")
    for role in ROLES:
        m = profile.role(role.name)
        print(
            f"{role.name:9} {m.model or '<unset>':46} {m.provider or '-':12} "
            f"{'free' if m.free else 'paid':5} {m.fallback or '-'}"
        )
    print(
        f"profile={'local' if profile.local else 'cloud'} "
        f"crew_timeout={profile.crew_timeout('coder'):.0f}s/{profile.crew_timeout('implementer'):.0f}s paid_allowed={profile.paid_allowed}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())