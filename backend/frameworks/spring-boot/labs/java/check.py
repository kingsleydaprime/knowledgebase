"""Mama Put API on Spring Boot, one stage per lesson: put a stage together, test it, send it the lesson's requests.

From the vault root:
    python3 labs/run.py spring-boot/java        check every stage (this script with no arguments)

From this folder:
    python3 check.py 012 014                    check only these stages
    python3 check.py --drift-only               only check that the lessons still show these files (fast)
    python3 check.py --assemble 014 DIR         write the whole project, as it is after lesson 014, to DIR
    python3 check.py --save 016 DIR --base 014  store DIR as stage 016: only what differs from its base is kept

stages/<lesson>/ holds the full new version of each file that lesson creates or changes. stages.json says which
stage each one builds on (`base`), what it deletes (`remove`), and which files its lesson prints in full (`embedded`).
Stages with a word after the number (004-nospecials) are experiments from inside a lesson, not lesson ends.
Requests for a new stage go in requests_for(). Projects are built in target/, which git ignores.

Needs Java 21 and PostgreSQL's initdb and pg_ctl. The Maven wrapper downloads Maven and the libraries once.
"""
import concurrent.futures as cf
import contextlib
import glob
import json
import os
import pathlib
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE.parent.parent
STAGES = HERE / "stages"
SPEC = HERE / "stages.json"
BUILD = HERE / "target"
SKIP = {"target", ".git", "HELP.md"}
SEED = "stages/012/seed.sql"
KEY = {"X-Staff-Key": "jollof123"}
PROBLEM = "application/problem+json"


def spec() -> dict:
    return json.loads(SPEC.read_text()) if SPEC.exists() else {}


def files_in(folder: pathlib.Path) -> dict[str, pathlib.Path]:
    return {p.relative_to(folder).as_posix(): p for p in sorted(folder.rglob("*"))
            if p.is_file() and SKIP.isdisjoint(p.relative_to(folder).parts)}


def overlay(stage: str) -> dict[str, pathlib.Path]:
    entry = spec()[stage]
    files = overlay(entry["base"]) if entry["base"] else {}
    for gone in entry["remove"]:
        del files[gone]
    return files | files_in(STAGES / stage)


def assemble(stage: str, dest: pathlib.Path) -> None:
    """Write the stage to dest, leaving unchanged files alone so Maven only recompiles what moved."""
    files = overlay(stage)
    if dest.exists():
        for rel, path in files_in(dest).items():
            if rel not in files:
                path.unlink()
    for rel, src in files.items():
        out = dest / rel
        if not out.exists() or out.read_bytes() != src.read_bytes():
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, out)


def lesson(stage: str) -> str:
    return pathlib.Path(glob.glob(f"{SUBJECT}/*/{stage.split('-')[0]}-*.md")[0]).read_text()


def save(stage: str, source: pathlib.Path, base: str | None) -> None:
    before, now = overlay(base) if base else {}, files_in(source)
    shutil.rmtree(STAGES / stage, ignore_errors=True)
    changed = [r for r, p in now.items() if r not in before or before[r].read_bytes() != p.read_bytes()]
    for rel in changed:
        out = STAGES / stage / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(now[rel], out)
    text = lesson(stage)
    data = spec()
    data[stage] = {"base": base, "remove": [r for r in before if r not in now],
                   "embedded": [r for r in changed if now[r].read_text().strip() in text]}
    SPEC.write_text(json.dumps(dict(sorted(data.items())), indent=2) + "\n")
    print(f"{stage}: {len(changed)} files kept, {len(data[stage]['embedded'])} printed in full in the lesson")


def drift() -> list[str]:
    return [f"{stage}: the lesson no longer shows {rel}" for stage, entry in spec().items()
            for rel in entry["embedded"] if (STAGES / stage / rel).read_text().strip() not in lesson(stage)]


# ---- running a stage

def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def postgres():
    """A throwaway cluster on 127.0.0.1, deleted afterwards. Yields its port."""
    folder, port = pathlib.Path(tempfile.mkdtemp(prefix="mama-put-pg-")), free_port()
    try:
        subprocess.run(["initdb", "-D", folder / "data", "-U", "postgres", "-A", "trust", "-E", "UTF8", "--no-sync"],
                       check=True, stdout=subprocess.DEVNULL)
        options = f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories='' -c logging_collector=off -c fsync=off"
        subprocess.run(["pg_ctl", "-D", folder / "data", "-w", "-t", "20", "-l", folder / "server.txt", "-o", options, "start"],
                       check=True, stdout=subprocess.DEVNULL)
        yield port
    finally:
        subprocess.run(["pg_ctl", "-D", folder / "data", "-m", "immediate", "stop"], capture_output=True)
        shutil.rmtree(folder, ignore_errors=True)


def psql(pg: int, db: str, *args: str) -> str:
    return subprocess.run(["psql", "-h", "127.0.0.1", "-p", str(pg), "-U", "postgres", "-d", db, "-qAt", "-v",
                           "ON_ERROR_STOP=1", *args], check=True, capture_output=True, text=True).stdout.strip()


def send(port: int, method: str, path: str, body=None, headers=None):
    data = body.encode() if isinstance(body, str) else None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method,
                                     headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(request, timeout=15) as answer:
            return answer.status, answer.read().decode(), answer.headers.get("Content-Type")
    except urllib.error.HTTPError as answer:
        return answer.code, answer.read().decode(), answer.headers.get("Content-Type")


def requests_for(stage: str, ok, race, sql) -> None:
    """ok(method, path, status, *texts the answer must contain, b=body, h=headers, ct=content type)."""
    if stage == "002":
        ok("GET", "/", 200, "Mama Put is open!")
        ok("GET", "/menu", 200, "Jollof")
        ok("GET", "/suya", 404)
        ok("POST", "/", 405)
    elif stage == "003":
        ok("GET", "/menu", 200, "Jollof")
    elif stage == "004":
        ok("GET", "/menu?available=true", 200, "Jollof")
        ok("GET", "/menu/specials", 200, "Beans")
        ok("GET", "/menu/99", 404)
        ok("GET", "/menu?available=maybe", 400)
        ok("POST", "/menu", 400, b={})
        ok("POST", "/menu", 201, '"name":null', '"priceNaira":0', b={"priceNaira": 0})
        ok("PATCH", "/menu/2", 200, "1400", "Beans", b={"priceNaira": 1400})
        ok("DELETE", "/menu/3", 204)
    elif stage == "004-nospecials":
        ok("GET", "/menu/specials", 400)
    elif stage in ("005", "006"):
        ok("PATCH", "/menu/2", 401, "kitchen-only", b={"priceNaira": 1400}, ct=PROBLEM)
        ok("PATCH", "/menu/2", 200, "1400", b={"priceNaira": 1400}, h=KEY)
        ok("GET", "/menu/99", 404, "dish-not-found", ct=PROBLEM)
        ok("GET", "/nope", 404, "not-found", "No route matches nope")
        ok("POST", "/menu", 500, b='{"name":', h=KEY)
        ok("GET", "/menu?available=maybe", 500)
        ok("POST", "/menu/2", 500, h=KEY)
        ok("DELETE", "/menu/1", 401)
        ok("DELETE", "/menu/1", 204, h=KEY)
        if stage == "006":
            ok("POST", "/menu", 201, b={"name": "Ofada", "priceNaira": 2000}, h=KEY)
            ok("POST", "/orders", 201, "4200", b={"dishId": 2, "quantity": 3})
            ok("POST", "/orders", 422, "dish-unavailable", b={"dishId": 3, "quantity": 1})
            ok("POST", "/orders", 422, "bad-quantity", b={"dishId": 2, "quantity": 21})
            ok("GET", "/orders/1", 200)
            ok("GET", "/orders/9", 404, "order-not-found")
            ok("PATCH", "/orders/1/status", 200, "ready", b={"status": "ready"})
            ok("GET", "/menu/specials", 200)
    elif stage == "007":
        ok("GET", "/menu", 200, "Jollof")
    elif stage == "008":
        ok("POST", "/menu", 201, '"name":null', b={"priceNaira": 0, "available": "maybe", "id": 99}, h=KEY)
        ok("GET", "/menu?maxPrice=0", 500)
        ok("GET", "/menu?maxPrice=1500", 200, "Jollof")
    elif stage == "009":
        ok("POST", "/menu", 400, "invalid-request", "name: must not be blank",
           "priceNaira: must be greater than or equal to 1", b={"priceNaira": 0}, h=KEY)
        ok("POST", "/menu", 400, "malformed-json", "or a value is missing or has the wrong type",
           b={"name": "Ofada", "priceNaira": "free"}, h=KEY)
        ok("POST", "/menu", 400, "malformed-json", b={"name": "Ofada"}, h=KEY)
        ok("GET", "/menu?maxPrice=cheap", 400, "Parameter maxPrice has the wrong type.")
        ok("GET", "/menu?available=maybe", 400, "Parameter available has the wrong type.")
        ok("GET", "/menu?maxPrice=0", 500)
        ok("POST", "/orders", 400, "quantity: must be greater than 0", b={"dishId": 1, "quantity": -3})
        ok("POST", "/orders", 422, "bad-quantity", b={"dishId": 1, "quantity": 21})
        ok("POST", "/orders", 404, "dish-not-found", b={"dishId": 99, "quantity": 1})
    elif stage == "010":
        ok("GET", "/menu?maxPrice=0", 400, '"path":"maxPrice"')
        ok("POST", "/menu", 400, '"path":"name"', '"path":"priceNaira"', b={"priceNaira": 0}, h=KEY)
        ok("GET", "/menu/99", 404, "Dish 99 was not found.")
    elif stage == "011":
        ok("GET", "/menu", 200, '"meta":{"count":3}')
        ok("GET", "/menu/2", 200, '{"data":{"id":2')
        ok("GET", "/menu/99", 404, "dish-not-found", "requestId")
        ok("POST", "/orders", 422, "dish-unavailable", "requestId", b={"dishId": 3, "quantity": 1})
        ok("POST", "/orders", 400, "malformed-json", "requestId", b='{"dishId":1,"quantity":1')
        ok("GET", "/suya", 404, "route-not-found", "requestId")
        ok("POST", "/menu/2", 405, "method-not-allowed", "requestId")
        ok("PATCH", "/menu/2", 401, "kitchen-only", "requestId", b={}, ct=PROBLEM)
    elif stage == "012":
        ok("GET", "/menu", 200, "Jollof")
        sql("SELECT string_agg(version, ',' ORDER BY installed_rank) FROM flyway_schema_history WHERE success", "001,002,003")
        sql("SELECT count(*) FROM dishes", "3")
    elif stage == "013":
        ok("GET", "/menu", 200, '"portionsLeft":40')
        ok("POST", "/menu", 201, '"id":4', '"portionsLeft":30',
           b={"name": "Ofada rice", "priceNaira": 2000, "portionsLeft": 30}, h=KEY)
        sql("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 2, 3000)", "")
        ok("DELETE", "/menu/1", 409, "dish-has-orders", h=KEY)
        ok("DELETE", "/menu/2", 204, h=KEY)
    elif stage == "014":
        for _ in range(5):
            race(portions=1, orders=2)
        for _ in range(3):
            race(portions=5, orders=20)
        ok("GET", "/orders/1", 200, "createdAt")
        ok("POST", "/orders", 422, "not-enough-portions", b={"dishId": 1, "quantity": 3})
    elif stage != "001":
        raise SystemExit(f"no requests written for stage {stage}: add them to requests_for()")


def check(stage: str, pg: int) -> tuple[int, list[str]]:
    count, problems, database = 0, [], stage[:3] >= "012"
    project, name = BUILD / stage, stage.replace("-", "_")
    assemble(stage, project)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SPRING_", "POSTGRES_", "DATABASE_"))}
    # Short-lived programs: skip the slow, thorough compiling Java does for servers that run for days.
    env["JAVA_TOOL_OPTIONS"] = "-XX:TieredStopAtLevel=1 -XX:+UseSerialGC"
    if database:
        for db in (f"test_{name}", f"run_{name}"):
            psql(pg, "postgres", "-c", f"CREATE DATABASE {db}")
        env["DATABASE_URL"] = f"jdbc:postgresql://127.0.0.1:{pg}/test_{name}"
    # `package` compiles, runs the stage's own tests, and makes the jar.
    built = subprocess.run(["./mvnw", "-B", "-ntp", "-q", "package"], cwd=project, env=env,
                           capture_output=True, text=True, timeout=600)
    if built.returncode:
        errors = [line[:300] for line in built.stdout.splitlines() if "ERROR" in line]
        return 1, [f"{stage}: build or tests failed", *errors[:8]]
    count += 1
    if stage == "001":
        return count, problems

    port, log = free_port(), BUILD / f"{stage}.txt"
    env["SERVER_PORT"] = str(port)
    if database:
        env["DATABASE_URL"] = f"jdbc:postgresql://127.0.0.1:{pg}/run_{name}"
        if stage != "012":
            env["SPRING_PROFILES_ACTIVE"] = "postgres"
    jar = next((project / "target").glob("*-SNAPSHOT.jar"))
    with log.open("w") as out:
        app = subprocess.Popen(["java", "-Xmx256m", "-jar", jar], env=env, stdout=out, stderr=subprocess.STDOUT)

    def ok(method, path, want, *has, b=None, h=None, ct=None):
        nonlocal count
        count += 1
        status, text, kind = send(port, method, path, b, h)
        missing = [x for x in has if x not in text]
        if status != want or missing or (ct and kind != ct):
            problems.append(f"{stage}: {method} {path} gave {status} {kind} {text[:200]} (wanted {want} {missing})")

    def sql(query, want):
        nonlocal count
        count += 1
        got = psql(pg, f"run_{name}", "-c", query)
        if got != want:
            problems.append(f"{stage}: {query} gave {got!r}, wanted {want!r}")

    def race(portions, orders):
        nonlocal count
        count += 1
        send(port, "PATCH", "/menu/1", {"portionsLeft": portions}, KEY)
        with cf.ThreadPoolExecutor(orders) as pool:
            jobs = [pool.submit(send, port, "POST", "/orders", {"dishId": 1, "quantity": 1}) for _ in range(orders)]
            got = sorted(job.result()[0] for job in jobs)
        if got != [201] * portions + [422] * (orders - portions):
            problems.append(f"{stage}: {orders} orders for {portions} portions gave {got}")

    try:
        deadline = time.monotonic() + 60
        while "Started MamaPutApplication" not in log.read_text():
            if app.poll() is not None or time.monotonic() > deadline:
                return count, [f"{stage}: the app did not start, see {log}"]
            time.sleep(0.2)
        if database:
            psql(pg, f"run_{name}", "-f", str(HERE / SEED))
        requests_for(stage, ok, race, sql)
    except Exception as error:  # one broken stage must not hide the others
        problems.append(f"{stage}: {type(error).__name__}: {error} {getattr(error, 'stderr', '') or ''}")
    finally:
        app.send_signal(signal.SIGTERM)
        app.wait(timeout=30)
    return count, problems


def main(args: list[str]) -> int:
    if args[:1] == ["--assemble"]:
        assemble(args[1], pathlib.Path(args[2]).resolve())
        return 0
    if args[:1] == ["--save"]:
        save(args[1], pathlib.Path(args[2]).resolve(), args[args.index("--base") + 1] if "--base" in args else None)
        return 0
    problems = drift()
    total = 0
    if "--drift-only" not in args:
        wanted = args or list(spec())
        BUILD.mkdir(exist_ok=True)
        with postgres() as pg, cf.ThreadPoolExecutor(4) as pool:  # four at a time keeps memory use modest
            for stage, (count, found) in zip(wanted, pool.map(lambda s: check(s, pg), wanted)):
                total += count
                problems += found
    print("\n".join(problems) or f"ok: {total} checks, and the lessons match the files")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
