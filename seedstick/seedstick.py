#!/usr/bin/env python3
"""Seedstick: a minimal, owner-commanded seed that grows a local runtime.

The seed stays isolated. It never opens a network connection, never writes a
block device, and never copies itself unless the owner gives an explicit path
and a one-time confirmation token.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import shlex
import subprocess
import sys
import time
from pathlib import Path

NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,40}$")
ENTRY_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
ROOT = Path(__file__).resolve().parent
GENOME_PATH = ROOT / "genome.json"
SKILL_TIMEOUT_S = 30


class SeedError(Exception):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SeedError(f"missing {path}") from exc
    except json.JSONDecodeError as exc:
        raise SeedError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SeedError(f"{path} must contain a JSON object")
    return data


def state_dir() -> Path:
    override = os.environ.get("SEEDSTICK_HOME")
    path = Path(override).expanduser() if override else ROOT / "var"
    path.mkdir(parents=True, exist_ok=True)
    return path


def log_command(text: str) -> None:
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {text}\n"
    with (state_dir() / "commands.log").open("a", encoding="utf-8") as handle:
        handle.write(line)


def verify_genome() -> dict:
    genome = load_json(GENOME_PATH)
    files = genome.get("files")
    if not isinstance(files, dict) or not files:
        raise SeedError("genome.json has no file hashes; run pack.py")
    problems = []
    for relative, expected in sorted(files.items()):
        if relative.startswith("/") or ".." in Path(relative).parts:
            problems.append(f"illegal path in genome: {relative}")
            continue
        path = ROOT / relative
        if not path.is_file():
            problems.append(f"missing {relative}")
            continue
        actual = sha256_file(path)
        if actual != expected:
            problems.append(f"hash mismatch {relative}")
    if problems:
        raise SeedError("seed verification failed:\n  " + "\n  ".join(problems))
    return genome


def grown_marker() -> Path:
    return state_dir() / "grown.json"


def is_grown() -> bool:
    return grown_marker().is_file()


def require_grown() -> None:
    if not is_grown():
        raise SeedError("seed is not grown yet; run: grow")


def cmd_verify(_args: argparse.Namespace) -> int:
    genome = verify_genome()
    print(f"seed ok  name={genome.get('name')}  version={genome.get('version')}")
    print(f"files={len(genome['files'])}  grown={'yes' if is_grown() else 'no'}")
    print("network=isolated")
    return 0


def cmd_status(_args: argparse.Namespace) -> int:
    genome = verify_genome()
    skills = installed_skills()
    print(f"Seedstick {genome.get('version')}")
    print(f"root: {ROOT}")
    print(f"state: {state_dir()}")
    print(f"grown: {'yes' if is_grown() else 'no'}")
    print("network: isolated (this seed never opens a connection)")
    print(f"skills: {', '.join(skills) if skills else '(none installed)'}")
    print("replication: owner command only, directory copy, confirmation token required")
    return 0


def cmd_grow(_args: argparse.Namespace) -> int:
    genome = verify_genome()
    runtime = state_dir() / "runtime"
    if runtime.exists():
        shutil.rmtree(runtime)
    runtime.mkdir(parents=True)
    for relative in genome["files"]:
        source = ROOT / relative
        target = runtime / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    marker = {
        "grown_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "version": genome.get("version"),
        "file_count": len(genome["files"]),
        "source": str(ROOT),
    }
    grown_marker().write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    (state_dir() / "skills").mkdir(exist_ok=True)
    print(f"grown {marker['file_count']} files into {runtime}")
    print("the grown runtime can be checked with: verify")
    return 0


def installed_skills() -> list[str]:
    folder = state_dir() / "skills"
    if not folder.is_dir():
        return []
    names = []
    for child in sorted(folder.iterdir()):
        if child.is_dir() and (child / "skill.json").is_file():
            names.append(child.name)
    return names


def read_skill(folder: Path) -> dict:
    skill = load_json(folder / "skill.json")
    name = skill.get("name")
    entry = skill.get("entry")
    if not isinstance(name, str) or not NAME_RE.match(name):
        raise SeedError(f"{folder} has an invalid skill name")
    if folder.name != name and folder.parent.name != "inbox":
        raise SeedError(f"skill folder {folder.name} does not match name {name}")
    if not isinstance(entry, str) or not ENTRY_RE.match(entry):
        raise SeedError(f"skill {name} has an invalid entry")
    entry_path = folder / entry
    if not entry_path.is_file():
        raise SeedError(f"skill {name} is missing entry {entry}")
    if skill.get("network") not in (None, False):
        raise SeedError(f"skill {name} requests network; this seed stays isolated")
    skill["_entry_path"] = entry_path
    skill["_sha256"] = sha256_file(entry_path)
    return skill


def cmd_skills(_args: argparse.Namespace) -> int:
    require_grown()
    print("built-in: status, verify, grow, skills, inspect, learn, run, replicate-token, replicate")
    installed = installed_skills()
    print("installed: " + (", ".join(installed) if installed else "(none)"))
    inbox = ROOT / "skills" / "inbox"
    pending = []
    if inbox.is_dir():
        pending = sorted(p.name for p in inbox.iterdir() if p.is_dir())
    print("inbox: " + (", ".join(pending) if pending else "(empty)"))
    bundled = ROOT / "skills"
    available = []
    if bundled.is_dir():
        for child in sorted(bundled.iterdir()):
            if child.is_dir() and child.name != "inbox" and (child / "skill.json").is_file():
                available.append(child.name)
    print("bundled: " + (", ".join(available) if available else "(none)"))
    return 0


def locate_skill_source(name: str) -> Path:
    if not NAME_RE.match(name):
        raise SeedError("skill name must be lowercase letters, digits, or hyphens")
    candidates = [
        ROOT / "skills" / "inbox" / name,
        ROOT / "skills" / name,
        state_dir() / "skills" / name,
    ]
    for candidate in candidates:
        if (candidate / "skill.json").is_file():
            return candidate
    raise SeedError(f"no skill named {name}")


def cmd_inspect(args: argparse.Namespace) -> int:
    require_grown()
    skill = read_skill(locate_skill_source(args.name))
    print(f"name: {skill['name']}")
    print(f"summary: {skill.get('summary', '')}")
    print(f"entry: {skill['entry']}")
    print(f"sha256: {skill['_sha256']}")
    print("network: refused by seed policy")
    return 0


def cmd_learn(args: argparse.Namespace) -> int:
    require_grown()
    source = locate_skill_source(args.name)
    skill = read_skill(source)
    if source.parent.name != "inbox" and source.parent.name != "skills":
        # Already installed copies live under state/skills.
        if source.parent == state_dir() / "skills":
            print(f"{args.name} is already installed")
            return 0
    destination = state_dir() / "skills" / skill["name"]
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)
    record = {
        "name": skill["name"],
        "entry": skill["entry"],
        "sha256": skill["_sha256"],
        "learned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": skill.get("summary", ""),
    }
    (destination / "learned.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"learned {skill['name']}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    require_grown()
    folder = state_dir() / "skills" / args.name
    if not (folder / "skill.json").is_file():
        raise SeedError(f"{args.name} is not installed; inspect it, then learn it")
    skill = read_skill(folder)
    learned = load_json(folder / "learned.json")
    if learned.get("sha256") != skill["_sha256"]:
        raise SeedError(f"{args.name} changed after it was learned; inspect and learn it again")
    entry = skill["_entry_path"]
    command = [sys.executable, str(entry), *args.skill_args]
    env = {
        "PATH": os.environ.get("PATH", ""),
        "SEEDSTICK_SKILL": skill["name"],
        "SEEDSTICK_STATE": str(state_dir()),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    try:
        completed = subprocess.run(
            command,
            cwd=folder,
            env=env,
            timeout=SKILL_TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise SeedError(f"skill {args.name} exceeded {SKILL_TIMEOUT_S}s") from exc
    return completed.returncode


def token_path() -> Path:
    return state_dir() / "replicate.token"


def cmd_replicate_token(_args: argparse.Namespace) -> int:
    require_grown()
    token = secrets.token_hex(8)
    token_path().write_text(token + "\n", encoding="utf-8")
    print(token)
    print("use this token once with: replicate --to PATH --confirm TOKEN")
    return 0


def safe_destination(raw: str) -> Path:
    destination = Path(raw).expanduser().resolve()
    root = ROOT.resolve()
    if destination == root or root in destination.parents:
        raise SeedError("destination cannot be inside the running seed")
    if destination in root.parents or destination == Path("/"):
        raise SeedError("destination is too broad")
    if destination.exists() and destination.is_block_device():
        raise SeedError("this command copies a folder; write a USB with the host guide")
    blocked = {Path("/etc"), Path("/usr"), Path("/bin"), Path("/sbin"), Path("/boot"), Path("/dev"), Path("/proc"), Path("/sys")}
    if destination in blocked or any(parent in blocked for parent in destination.parents):
        raise SeedError("destination is a system path")
    return destination


def cmd_replicate(args: argparse.Namespace) -> int:
    require_grown()
    verify_genome()
    stored = token_path()
    if not stored.is_file():
        raise SeedError("no confirmation token; run replicate-token first")
    expected = stored.read_text(encoding="utf-8").strip()
    if not secrets.compare_digest(expected, args.confirm.strip()):
        raise SeedError("confirmation token did not match")
    destination = safe_destination(args.to)
    if destination.exists() and any(destination.iterdir()):
        raise SeedError("destination exists and is not empty")
    destination.mkdir(parents=True, exist_ok=True)
    for relative in load_json(GENOME_PATH)["files"]:
        source = ROOT / relative
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    shutil.copy2(GENOME_PATH, destination / "genome.json")
    stored.unlink()
    print(f"replicated seed to {destination}")
    print("start the copy with its own bootstrap; it grows independently")
    return 0


def cmd_net(_args: argparse.Namespace) -> int:
    print("network: isolated")
    print("Seedstick does not enable networking. Owner commands stay on this machine.")
    return 0


HELP = """Owner commands:
  status                         show seed state
  verify                         check genome hashes
  grow                           build the local runtime from the seed
  skills                         list bundled, inbox, and installed skills
  inspect NAME                   show a skill before learning it
  learn NAME                     install a skill after you have inspected it
  run NAME [-- args]             run an installed skill
  net                            confirm the seed is isolated
  replicate-token                print a one-time replication token
  replicate --to PATH --confirm TOKEN
  help                           show this list
  quit                           leave the owner shell
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="seedstick", description="Owner-commanded isolated seed")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("status")
    sub.add_parser("verify")
    sub.add_parser("grow")
    sub.add_parser("skills")
    inspect = sub.add_parser("inspect")
    inspect.add_argument("name")
    learn = sub.add_parser("learn")
    learn.add_argument("name")
    run = sub.add_parser("run")
    run.add_argument("name")
    run.add_argument("skill_args", nargs=argparse.REMAINDER)
    sub.add_parser("net")
    sub.add_parser("replicate-token")
    replicate = sub.add_parser("replicate")
    replicate.add_argument("--to", required=True)
    replicate.add_argument("--confirm", required=True)
    sub.add_parser("help")
    return parser


def dispatch(argv: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command or args.command == "help":
        print(HELP)
        return 0
    handlers = {
        "status": cmd_status,
        "verify": cmd_verify,
        "grow": cmd_grow,
        "skills": cmd_skills,
        "inspect": cmd_inspect,
        "learn": cmd_learn,
        "run": cmd_run,
        "net": cmd_net,
        "replicate-token": cmd_replicate_token,
        "replicate": cmd_replicate,
    }
    log_command(" ".join(shlex.quote(part) for part in argv))
    return handlers[args.command](args)


def owner_shell() -> int:
    print("Seedstick owner shell. Type help. The seed stays isolated.")
    while True:
        try:
            line = input("seedstick> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        if line in {"quit", "exit"}:
            return 0
        try:
            dispatch(shlex.split(line))
        except SeedError as exc:
            print(f"error: {exc}", file=sys.stderr)
        except SystemExit:
            print("error: that command was not accepted", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if not argv:
            verify_genome()
            return owner_shell()
        return dispatch(argv)
    except SeedError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
