"""Repository entry point. Keep the old Mac ABI 1 replay fixtures separate from authoring."""
import json
from pathlib import Path
import re
import runpy
import sys
from urllib.parse import urlsplit


tool = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                          "skills/versenotch-music-provider/scripts/pack-provider-v3.py"))
write = tool["write"]


# Only used by the historical Plugins/music-v3 regression builder.
MUSIC_PROVIDER_HOSTS = {
    "kugou": {
        "playback": "gateway.kugou.com",
        "registerDevice": "userservice.kugou.com",
        "recommendations": "m.kugou.com",
        "cloudTracks": "gateway.kugou.com",
        "publicTracks": "gateway.kugou.com",
        "legacyPublicTracks": "mobiles.kugou.com",
        "qrCreate": "login-user.kugou.com",
        "qrPoll": "login-user.kugou.com",
        "ownedPlaylists": "gateway.kugou.com",
        "resolve": "m.kugou.com",
        "search": "songsearch.kugou.com",
        "lyrics": "m.kugou.com"
    },
    "netease": {
        "legacySearch": "music.163.com",
        "lyrics": "interface3.music.163.com",
        "/api/cloudsearch/pc": "interface.music.163.com",
        "/api/login/qrcode/client/login": "interface.music.163.com",
        "/api/login/qrcode/unikey": "interface.music.163.com",
        "/api/personalized/playlist": "interface.music.163.com",
        "/api/playmode/intelligence/list": "interface.music.163.com",
        "/api/radio/like": "interface.music.163.com",
        "/api/song/enhance/player/url/v1": "interface.music.163.com",
        "/api/song/like/get": "interface.music.163.com",
        "/api/user/playlist": "interface.music.163.com",
        "/api/v1/discovery/simiSong": "interface.music.163.com",
        "/api/v1/radio/get": "interface.music.163.com",
        "/api/v3/discovery/recommend/songs": "interface.music.163.com",
        "/api/v3/song/detail": "interface.music.163.com",
        "/api/v6/playlist/detail": "interface.music.163.com",
        "/api/w/nuser/account/get": "interface.music.163.com"
    },
    "qq": {
        "recommendations": "c.y.qq.com",
        "publicTracks": "c.y.qq.com",
        "qrCreate": "ssl.ptlogin2.qq.com",
        "qrPoll": "ssl.ptlogin2.qq.com",
        "checkSignature": "ssl.ptlogin2.graph.qq.com",
        "loginJump": "graph.qq.com",
        "authorize": "graph.qq.com",
        "loginCallback": "y.qq.com",
        "musicRPC": "u.y.qq.com",
        "lyrics": "c.y.qq.com",
        "legacySearch": "c.y.qq.com"
    }
}

def music_provider_valid(config):
    provider = config.get("provider")
    if not isinstance(provider, str) or provider not in MUSIC_PROVIDER_HOSTS:
        return False
    if not set(config) <= {"provider", "endpoints", "rpc"}:
        return False
    if "rpc" in config:
        rpc = config["rpc"]
        if provider != "qq" or not isinstance(rpc, dict) or not rpc:
            return False
        for operation, name in rpc.items():
            if (operation not in {"login", "ownedPlaylists", "playlistTracks", "resolve", "search"}
                    or not isinstance(name, str) or len(name) > 128
                    or not re.fullmatch(r"[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+/[A-Za-z0-9_]+", name)):
                return False
    endpoints = config.get("endpoints", {})
    if "endpoints" in config and (not isinstance(endpoints, dict) or not endpoints):
        return False
    for operation, address in endpoints.items():
        host = MUSIC_PROVIDER_HOSTS[provider].get(operation)
        if not host or not isinstance(address, str):
            return False
        parts = urlsplit(address)
        if (address != f"https://{host}{parts.path}"
                or not re.fullmatch(r"/[a-zA-Z0-9._/&=-]{1,255}", parts.path)
                or any(part in ("", ".", "..") for part in parts.path[1:].split("/"))
                or (operation.startswith("/api/") and not parts.path.startswith("/eapi/"))):
            return False
    return True



def build(source, platform, plugin_id, name, author, license, version, minimum="0.5.5"):
    if platform == "dynamic":
        return tool["build"](source, plugin_id, name, author, license, version, minimum)
    if platform not in MUSIC_PROVIDER_HOSTS or (source / "config.json").exists():
        raise ValueError("For standard packages, omit --provider and use config.json")
    print("Legacy ABI 1 regression fixture only. Incompatible with the current market and Mac.", file=sys.stderr)
    profile = json.loads((source / "profiles" / f"{platform}.json").read_text())
    if not music_provider_valid(profile) or profile["provider"] != platform:
        raise ValueError("Invalid legacy route")
    files = tool["base_files"](profile, plugin_id, name, author, license, version, "0.6.0")
    files.update(tool["compile_wasm"](source, platform, True))
    return files


if __name__ == "__main__":
    tool["main"](legacy_builder=build)
