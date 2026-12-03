"""Smoke client for the 25/09 installation video.

Talks to a local echo_env server and prints the tool result in one line,
so the test modification is readable on a screen recording.

`.sync()` is required: list_tools() and call_tool() are async on EnvClient,
and a plain `with EchoEnv(...)` only makes reset() synchronous.
"""

from echo_env import EchoEnv


def main() -> None:
    with EchoEnv(base_url="http://localhost:8000").sync() as env:
        env.reset()
        tools = env.list_tools()
        print("tools:", [tool.name for tool in tools])
        echoed = env.call_tool("echo_message", message="Olá, MC851")
        print("echo:", echoed)


if __name__ == "__main__":
    main()
