import json
import urllib.request

API = "https://api.github.com/repos/infinityf4p/TiebaPure-iOS/releases/latest"


def pick_description(body: str) -> str:
    for line in (body or "").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        return s.lstrip("-* ").strip()[:200]
    return ""


def main():
    req = urllib.request.Request(API, headers={"User-Agent": "tiebapure-source-sync"})
    with urllib.request.urlopen(req) as r:
        rel = json.load(r)

    assets = [a for a in rel["assets"] if a["name"].endswith(".ipa")]
    if not assets:
        raise SystemExit("no ipa asset in latest release")
    asset = assets[0]

    with open("source.json", encoding="utf-8") as f:
        src = json.load(f)

    app = src["apps"][0]
    app["version"] = rel["tag_name"].lstrip("v")
    app["versionDate"] = rel["published_at"][:10]
    app["versionDescription"] = pick_description(rel.get("body"))
    app["downloadURL"] = asset["browser_download_url"]
    app["size"] = asset["size"]

    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(src, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"synced to {app['version']} ({asset['name']})")


if __name__ == "__main__":
    main()
