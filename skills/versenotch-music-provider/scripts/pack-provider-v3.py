#!/usr/bin/env python3
"""Build an unsigned VerseNotch music-provider API 3 candidate for review."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

MINIMUM = "0.5.5"
PUBLIC_MINIMUM = "0.5.6"
HOSTS = {"netease", "qq", "kugou"}
AUTH = {"auth.begin", "auth.advance", "auth.logout"}
LIBRARY = {"library.playlists", "library.tracks"}
OPERATIONS = AUTH | LIBRARY | {"search", "playback.resolve", "lyrics"}
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*(?:\.[a-z][a-z0-9]*(?:-[a-z0-9]+)*){2,}")
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_limited(path, limit):
    with path.open("rb") as f:
        data = f.read(limit + 1)
    require(0 < len(data) <= limit, f"{path.name} must be 1..{limit} bytes")
    return data


def check_keys(obj, required, optional, label):
    require(isinstance(obj, dict), f"{label} must be an object")
    missing, extra = required - obj.keys(), obj.keys() - required - optional
    require(not missing, f"{label} missing fields: {sorted(missing)}")
    require(not extra, f"{label} unknown fields: {sorted(extra)}")


def check_host(value, wildcard=False):
    require(isinstance(value, str), "Expected a DNS name")
    host = value.removeprefix("*.") if wildcard else value
    labels = host.split(".")
    require(len(host) <= 253 and len(labels) >= 2 and all(LABEL.fullmatch(x) for x in labels)
            and labels[-1][0].isalpha() and labels[-1] not in {"local", "localhost"},
            f"Invalid DNS name: {value!r}")


def operations(values, allowed, label):
    require(isinstance(values, list) and values and
            all(isinstance(x, str) and x in allowed for x in values), f"Invalid {label}")
    return set(values)


def validate_config(c):
    require(isinstance(c, dict) and c.get("contract") == "music-provider",
            'Use contract "music-provider" and an explicit runtime. Legacy profiles are unsupported.')
    runtime = c.get("runtime")
    require(runtime in ("host", "gateway", "wasm", "reviewed-js"), "Expected runtime host, gateway, wasm or reviewed-js")
    host = runtime == "host"
    fields = {"contract", "runtime", "prompt", "hint", "capabilities", "mediaHosts", "routes"}
    check_keys(c, fields | ({"hostProvider"} if host else set()), {"browse", "artworkHosts"}, "config")
    if host:
        require(isinstance(c["hostProvider"], str) and c["hostProvider"] in HOSTS,
                "hostProvider must be netease, qq or kugou")
    for key, limit in (("prompt", 220), ("hint", 80), ("browse", 80)):
        if key in c:
            require(isinstance(c[key], str) and (key == "browse" or c[key].strip()) and len(c[key]) <= limit,
                    f"Invalid {key} (maximum {limit} characters)")
    for key in ("mediaHosts", "artworkHosts"):
        hosts = c.get(key, [])
        require(isinstance(hosts, list) and (1 if key == "mediaHosts" else 0) <= len(hosts) <= 24,
                f"Invalid {key} count")
        for name in hosts:
            check_host(name, wildcard=True)

    caps = operations(c["capabilities"], OPERATIONS, "capabilities")
    require(len(caps) == len(c["capabilities"]), "Duplicate capabilities")
    require("playback.resolve" in caps and ("search" in caps or LIBRARY <= caps),
            "Require playback.resolve and either search or both library operations")
    for group in (AUTH, LIBRARY):
        require(not group & caps or group <= caps, f"Declare these together: {sorted(group)}")
    login = AUTH <= caps
    if runtime == "gateway":
        require(not caps & (AUTH | LIBRARY), "Gateway supports public search, playback.resolve and lyrics only")
    if runtime in ("host", "reviewed-js"):
        require(login, f"{runtime} requires all auth operations")
    routes = c["routes"]
    require(isinstance(routes, dict) and 1 <= len(routes) <= 24, "Expected 1..24 routes")
    exchange = False
    gateway_ops = set()
    for name, route in routes.items():
        require(re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", name), f"Invalid route name: {name}")
        check_keys(route, {"host", "method", "prefix", "operations"}, {"credential"}, name)
        check_host(route["host"])
        require(route["method"] in ("GET", "POST"), f"{name}: expected GET or POST")
        path = route["prefix"]
        require(isinstance(path, str) and re.fullmatch(r"/[a-zA-Z0-9._~/-]{0,511}", path)
                and (path == "/" or all(p not in ("", ".", "..") for p in path[1:].split("/"))),
                f"{name}: invalid prefix")
        ops = operations(route["operations"], caps, f"{name}.operations")
        if runtime == "gateway":
            require(route["method"] == "GET" and len(route["operations"]) == 1 and not gateway_ops & ops,
                    f"{name}: gateway requires exactly one GET route per operation")
            gateway_ops.update(ops)
        if "credential" in route:
            require(login and route["credential"] in ("bearer", "signature", "exchange"),
                    f"{name}: invalid credential or missing auth operations")
        is_exchange = route.get("credential") == "exchange"
        if not host:
            require(all((op == "auth.advance") == is_exchange for op in ops),
                    f"{name}: reserve exchange routes exclusively for auth.advance")
        exchange |= is_exchange
    require(runtime != "gateway" or gateway_ops == caps, "Missing a gateway route")
    require(host or not login or exchange, "Login needs an auth.advance exchange route")


def version_tuple(text):
    require(len(text) <= 32 and re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", text),
            "Use a three-part numeric version without leading zeros")
    parts = tuple(map(int, text.split(".")))
    require(max(parts) < 2**63, "Version component out of range")
    return parts


def base_files(config, plugin_id, name, author, license, version, minimum):
    require(len(plugin_id) <= 128 and ID.fullmatch(plugin_id)
            and not plugin_id.startswith(("builtin.", "com.verse-notch.")), "Invalid plugin ID")
    if plugin_id in {"app.versenotch." + host for host in HOSTS}:
        require(config.get("hostProvider") == plugin_id.split(".")[-1], "Reserved ID must use its matching hostProvider")
    version_tuple(version)
    runtime = config.get("runtime")
    public = runtime == "gateway" or (runtime == "wasm" and "auth.begin" not in config["capabilities"])
    floor = PUBLIC_MINIMUM if public else MINIMUM
    if minimum is None:
        minimum = floor
    require(version_tuple(minimum) >= version_tuple(floor), f"minAppVersion must be at least {floor}")
    for key, value, limit in (("name", name, 80), ("author", author, 100), ("license", license, 100)):
        require(value and value.strip() == value and len(value.encode()) <= limit, f"Invalid {key}")
    manifest = dict(manifestVersion=1, id=plugin_id, name=name, type="music-provider", version=version,
                    author=author, license=license, minAppVersion=minimum, pluginAPIVersion=3,
                    entry="config.json", permissions=[])
    files = {}
    for key, obj in (("manifest.json", manifest), ("config.json", config)):
        files[key] = json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                                separators=(",", ":")).encode()
        require(len(files[key]) <= 64 << 10, f"{key} exceeds 64 KiB")
    return files


def compile_wasm(source, provider, login):
    modules = ["protocol", "credential"] if login else ["protocol"]
    require((source / "go.mod").is_file() and all((source / x).is_dir() for x in modules),
            "Expected go.mod, protocol/ and (only for login) credential/")
    require(login or not (source / "credential").exists(), "Public sources cannot include credential/")
    files = {}
    with tempfile.TemporaryDirectory() as tmp:
        for kind in modules:
            target = Path(tmp) / (kind + ".wasm")
            subprocess.run(["go", "build", "-mod=readonly", "-trimpath", "-buildvcs=false", "-ldflags",
                            "-s -w -buildid= -X main.provider=" + provider, "-o", str(target), "./" + kind],
                           cwd=source, env=dict(os.environ, GOOS="wasip1", GOARCH="wasm", CGO_ENABLED="0",
                                                GOWORK="off"), check=True)
            data = read_limited(target, 6 << 20)
            require(data.startswith(b"\0asm\1\0\0\0"), f"Invalid {target.name}")
            files[target.name] = data
    return files


def build(source, plugin_id, name, author, license, version, minimum=None):
    raw = read_limited(source / "config.json", 64 << 10)
    config = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    validate_config(config)
    files = base_files(config, plugin_id, name, author, license, version, minimum)
    runtime = config["runtime"]
    if runtime == "wasm":
        files.update(compile_wasm(source, "plugin." + plugin_id, "auth.begin" in config["capabilities"]))
    elif runtime == "reviewed-js":
        js = read_limited(source / "adapter.cjs", 512 << 10)
        require(js.decode("utf-8").strip(), "Empty adapter.cjs")
        # Opt-in template substitution. Plugin IDs contain only DNS-safe ASCII.
        js = js.replace(b"__VN_MANIFEST_ID__", plugin_id.encode("ascii"))
        require(len(js) <= 512 << 10, "Generated adapter.cjs exceeds 512 KiB")
        files["adapter.cjs"] = js
    return files


def write(path, files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in files.items():
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    require(buffer.tell() <= 10 << 20, "Candidate exceeds 10 MiB")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(buffer.getbuffer())


def main(legacy_builder=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory containing config.json and runtime sources")
    parser.add_argument("output", type=Path)
    parser.add_argument("--min-app", help="Minimum client version (defaults to the runtime's first supported version)")
    if legacy_builder:
        parser.add_argument("--provider", help=argparse.SUPPRESS)
    for field in ("id", "name", "author", "license", "version"):
        parser.add_argument("--" + field, required=True)
    a = parser.parse_args()
    try:
        require(a.output.suffix in (".vnplugin", ".candidate"), "Use .vnplugin or .candidate")
        args = (a.id, a.name, a.author, a.license, a.version, a.min_app)
        if legacy_builder and a.provider:
            files = legacy_builder(a.source, a.provider, *args)
        else:
            files = build(a.source, *args)
        write(a.output, files)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(a.output, hashlib.sha256(a.output.read_bytes()).hexdigest())
    print("Unsigned candidate. Requires market verification. No local import.", file=sys.stderr)


if __name__ == "__main__":
    main()
