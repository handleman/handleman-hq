

def test_report_forwards_the_manual_gate(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 1

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["report", "--fail-on-manual"]) == 1
    assert calls == [("swarm.report", ["--fail-on-manual"])]


def test_spec_check_forwards_to_readiness(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["spec-check", "--strict"]) == 0
    assert calls == [("swarm.readiness", ["--strict"])]


def test_run_forwards_leading_options(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["run", "--verify-only", "--spec", "045", "--task", "T3"]) == 0
    assert calls == [
        ("swarm.flow", ["--verify-only", "--spec", "045", "--task", "T3"])
    ]


def test_accept_forwards_the_live_gate(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["accept", "--live", "--strict"]) == 0
    assert calls == [("swarm.drivers.acceptance", ["--live", "--strict"])]


def test_preflight_forwards_its_probe_flags(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["preflight", "--offline", "--probe", "--probe-tools"]) == 0
    assert calls == [
        ("swarm.preflight", ["--offline", "--probe", "--probe-tools"])
    ]


def test_bench_forwards_its_options(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["bench", "--live", "--case", "004"]) == 0
    assert calls == [("swarm.drivers.bench", ["--live", "--case", "004"])]


def test_child_help_is_forwarded_not_intercepted(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["preflight", "--help"]) == 0
    assert calls == [("swarm.preflight", ["--help"])]


def test_version_still_works(capsys):
    from swarm import cli

    assert cli.main(["--version"]) == 0
    assert capsys.readouterr().out.startswith("hq ")



def test_route_forwards_to_routing(monkeypatch):
    from swarm import cli

    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["route", "--explain", "--json"]) == 0
    assert calls == [("swarm.routing", ["--explain", "--json"])]
