"""Run the README's synchronous quick start against the official echo_env Space.

It records a real transcript (commands, observation, reward, done) that slide 8
shows as text inside a terminal card, and saves it to
data/demo/<date>-echo-session.txt.

The echo_env client is imported from a clone of OpenEnv in OpenEnv/, which this
repository does not include (`git clone https://github.com/openenv/OpenEnv.git
OpenEnv`; our analysis of 2026-09-15 used commit da592956), and the `openenv`
package comes from PyPI at the version we analyze:

    PYTHONPATH=OpenEnv/envs uv run --with openenv==0.4.2 tools/demo_echo_session.py

Pass a different base URL (e.g. a local server) as the first argument:

    PYTHONPATH=OpenEnv/envs uv run --with openenv==0.4.2 tools/demo_echo_session.py http://localhost:8000
"""

import datetime as dt
import sys
import time
from pathlib import Path

from echo_env import CallToolAction, EchoEnv

DEFAULT_BASE_URL = "https://openenv-echo-env.hf.space"
MESSAGE = "Olá, MC851!"
OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "demo"


def main() -> None:
    base_url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE_URL
    lines: list[str] = []
    raw_lines: list[str] = []

    def log(text: str = "") -> None:
        print(text)
        lines.append(text)

    started = time.perf_counter()
    with EchoEnv(base_url=base_url).sync() as env:
        log(f">>> env = EchoEnv(base_url=\"{base_url}\").sync()")
        result = env.reset()
        log(">>> result = env.reset()")
        log(f"observation: {type(result.observation).__name__}")
        log(f"reward: {result.reward!r}  done: {result.done!r}")
        log()
        tools = env.list_tools()
        log(">>> [tool.name for tool in env.list_tools()]")
        log(repr([tool.name for tool in tools]))
        log()
        result = env.step(CallToolAction(tool_name="echo_message", arguments={"message": MESSAGE}))
        log(f">>> result = env.step(CallToolAction(tool_name=\"echo_message\", arguments={{\"message\": \"{MESSAGE}\"}}))")
        tool_result = getattr(result.observation, "result", None)
        data = tool_result.get("data") if isinstance(tool_result, dict) else tool_result
        log(f"observation.result[\"data\"]: {data!r}")
        log(f"reward: {result.reward!r}  done: {result.done!r}")
        raw_lines.append(f"# raw step observation: {result.observation!r}")
    elapsed = time.perf_counter() - started

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc)
    out = OUT_DIR / f"{stamp.date().isoformat()}-echo-session.txt"
    header = [
        f"# echo_env session recorded {stamp.isoformat(timespec='seconds')}",
        f"# base_url: {base_url}",
        f"# openenv version: {_openenv_version()}",
        f"# elapsed: {elapsed:.1f}s",
        "",
    ]
    out.write_text("\n".join(header + lines + [""] + raw_lines) + "\n")
    print(f"\nwrote {out.relative_to(OUT_DIR.parents[1])}")


def _openenv_version() -> str:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("openenv")
    except PackageNotFoundError:
        return "unknown"


if __name__ == "__main__":
    main()
