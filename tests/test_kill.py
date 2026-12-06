"""075 AC-5: a timeout kills the child process group and leaves no orphan."""

from __future__ import annotations

import os
import subprocess
import sys
import time

import pytest

from swarm.tools_guarded import run_with_timeout


def test_timeout_kills_the_process_group() -> None:
    marker = f"/tmp/hq-orphan-{os.getpid()}-{time.time_ns()}"
    code = (
        "import subprocess,sys,time;"
        f"p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']);"
        f"open({marker!r},'w').write(str(p.pid));"
        "time.sleep(30)"
    )
    with pytest.raises(subprocess.TimeoutExpired):
        run_with_timeout(
            [sys.executable, "-c", code],
            cwd=".",
            env=dict(os.environ),
            timeout=0.5,
        )
    # The parent and its child were killed; the pid file was written first.
    assert os.path.exists(marker)
    with open(marker) as fh:
        pid = int(fh.read())
    deadline = time.time() + 3
    while time.time() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        os.unlink(marker)
        pytest.fail(f"grandchild {pid} survived the timeout")
    os.unlink(marker)
