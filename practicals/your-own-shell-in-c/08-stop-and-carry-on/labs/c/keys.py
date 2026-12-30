"""Presses Ctrl-C and Ctrl-Z in danfo, in a pretend terminal, and checks what it says.

    python3 keys.py ./danfo
"""
import os
import pty
import select
import signal
import sys
import time

CTRL_C, CTRL_D, CTRL_Z = "\x03", "\x04", "\x1a"


def talk(steps):
    """Types each step, waiting for the text that should come back before the next one."""
    pid, terminal = pty.fork()
    if pid == 0:
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # Python ignores it, and programs would inherit that
        os.execv(sys.argv[1], [sys.argv[1]])
    seen = ""
    for keys, wanted in [("", "danfo> ")] + steps:
        time.sleep(0.2)  # give the last program time to start
        os.write(terminal, keys.encode())
        seen, limit = "", time.time() + 5
        while wanted not in seen:
            if not select.select([terminal], [], [], max(0, limit - time.time()))[0]:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
                return f"after {keys!r} I wanted {wanted!r} but saw {seen!r}"
            seen += os.read(terminal, 4096).decode().replace("\r", "")
    os.kill(pid, signal.SIGKILL)
    os.waitpid(pid, 0)
    return None


CHECKS = {
    "Ctrl-C ends the program, not danfo": [("sleep 60\n", "sleep 60\n"), (CTRL_C, "danfo [130]> ")],
    "Ctrl-C leaves the background alone": [
        ("sleep 60 &\n", "[1] running"), ("sleep 61\n", "sleep 61\n"), (CTRL_C, "danfo [130]> "),
        ("jobs\n", "[1] running   sleep 60 &\n")],
    "Ctrl-Z, bg, fg": [
        ("sleep 60\n", "sleep 60\n"), (CTRL_Z, "[1] stopped   sleep 60\ndanfo [148]> "),
        ("bg\n", "[1] running   sleep 60\n"), ("fg\n", "fg\nsleep 60\n"), (CTRL_C, "danfo [130]> ")],
    "a pipeline stops as one job": [
        ("sleep 60 | cat | cat\n", "cat\n"),
        (CTRL_Z, "^Z\n[1] stopped   sleep 60 | cat | cat\ndanfo [148]> "),
        ("jobs\n", "jobs\n[1] stopped   sleep 60 | cat | cat\ndanfo> ")],
    "a background program can't steal the keyboard": [
        ("cat &\n", "[1] running"), ("echo x\n", "[1] stopped   cat &\n"),
        ("fg\n", "fg\ncat &\n"), ("hello\n", "hello\nhello\n"), (CTRL_D, "danfo> ")],
    "a finished job is reported": [("sleep 0.1 &\n", "[1] running"), ("sleep 0.3\n", "[1] finished  sleep 0.1 &\n")],
}

problems = 0
for name, steps in CHECKS.items():
    problem = talk(steps)
    if problem:
        problems += 1
        print(f"FAILED: {name}: {problem}")
print(f"{len(CHECKS) - problems} passed, {problems} failed")
sys.exit(problems > 0)
