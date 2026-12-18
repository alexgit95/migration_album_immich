#!/usr/bin/env python3
"""Migre un album d'une instance Immich vers une autre (correspondance par chemin de fichier)."""

import argparse
import getpass
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

__version__ = "0.2.1"

EXIT_OK, EXIT_FAILURES, EXIT_FATAL = 0, 1, 2
DEFAULT_SRC_PREFIX = "/media/nas"
DEFAULT_DST_PREFIX = "/mnt/synology_photos"
CONFIG_KEYS = {"album", "src-url", "src-key", "dst-url", "dst-key", "src-prefix", "dst-prefix", "dry-run"}
PAGE_SIZE = 1000

PROMPTS = [
    ("album", "Nom de l'album", False),
    ("src_url", "URL Immich source", False),
    ("src_key", "Clé API source", True),
    ("dst_url", "URL Immich cible", False),
    ("dst_key", "Clé API cible", True),
]


class FatalError(Exception):
    pass


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--album", help="nom de l'album à migrer")
    p.add_argument("--src-url", help="URL de l'instance source")
    p.add_argument("--src-key", help="clé API de la source")
    p.add_argument("--dst-url", help="URL de l'instance cible")
    p.add_argument("--dst-key", help="clé API de la cible")
    p.add_argument("--src-prefix", help=f"préfixe des chemins source (défaut: {DEFAULT_SRC_PREFIX})")
    p.add_argument("--dst-prefix", help=f"préfixe des chemins cible (défaut: {DEFAULT_DST_PREFIX})")
    p.add_argument("--dry-run", action="store_true", help="aucune écriture, affiche ce qui serait fait")
    p.add_argument("--config", help="fichier .properties (clé=valeur) ; les arguments passés en ligne de commande priment")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p.parse_args()


def load_properties(path):
    props = {}
    try:
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                line = line.strip()
                if not line or line[0] in "#!":
                    continue
                key, sep, value = line.partition("=")
                key = key.strip()
                if not sep or key not in CONFIG_KEYS:
                    raise FatalError(f"{path}, ligne {n} : clé ou format invalide « {line} »")
                props[key] = value.strip()
    except OSError as e:
        raise FatalError(f"Lecture impossible de {path} : {e.strerror}")
    return props


def apply_config(args):
    props = load_properties(args.config) if args.config else {}
    for key in CONFIG_KEYS - {"dry-run"}:
        attr = key.replace("-", "_")
        if not getattr(args, attr) and props.get(key):
            setattr(args, attr, props[key])
    if props.get("dry-run", "").lower() in ("true", "1", "yes", "oui"):
        args.dry_run = True
    args.src_prefix = args.src_prefix or DEFAULT_SRC_PREFIX
    args.dst_prefix = args.dst_prefix or DEFAULT_DST_PREFIX


def fill_missing(args):
    missing = [(name, label, secret) for name, label, secret in PROMPTS if not getattr(args, name)]
    if not missing:
        return
    if not sys.stdin.isatty():
        flags = ", ".join("--" + n.replace("_", "-") for n, _, _ in missing)
        raise FatalError(f"Arguments manquants : {flags}")
    for name, label, secret in missing:
        value = ""
        while not value:
            ask = getpass.getpass if secret else input
            value = ask(f"{label} : ").strip()
        setattr(args, name, value)


def normalize_url(url):
    url = url.strip()
    if "://" not in url:
        url = "http://" + url
    return url.rstrip("/")


class Immich:
    def __init__(self, base_url, api_key, label):
        self.base = base_url + "/api"
        self.key = api_key
        self.label = label

    def call(self, method, path, params=None, body=None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("x-api-key", self.key)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            if e.code in (401, 403):
                raise FatalError(
                    f"{self.label} : accès refusé ({e.code}) sur {method} {path}. "
                    f"Vérifier la clé API et ses permissions. {detail}"
                )
            raise FatalError(f"{self.label} : erreur HTTP {e.code} sur {method} {path} : {detail}")
        except urllib.error.URLError as e:
            raise FatalError(f"{self.label} : connexion impossible à {self.base} ({e.reason})")
        return json.loads(raw) if raw else None

    def find_albums(self, name):
        albums = self.call("GET", "/albums", {"name": name}) or []
        return [a for a in albums if a.get("albumName") == name]

    def album_assets(self, album):
        if isinstance(album.get("assets"), list) and album["assets"]:
            return album["assets"]
        assets, page = [], 1
        while page:
            res = self.call("POST", "/search/metadata", body={"albumIds": [album["id"]], "size": PAGE_SIZE, "page": page})
            block = res["assets"]
            assets.extend(block["items"])
            page = int(block["nextPage"]) if block.get("nextPage") else None
        return assets

    def find_asset_by_path(self, path):
        res = self.call("POST", "/search/metadata", body={"originalPath": path, "size": 10})
        for item in res["assets"]["items"]:
            if item.get("originalPath") == path:
                return item["id"]
        return None


def map_path(path, src_prefix, dst_prefix):
    src_prefix = src_prefix.rstrip("/")
    if path != src_prefix and not path.startswith(src_prefix + "/"):
        return None
    return dst_prefix.rstrip("/") + path[len(src_prefix):]


def pick_source_album(src, name):
    albums = src.find_albums(name)
    if not albums:
        raise FatalError(f"Aucun album source nommé « {name} ».")
    if len(albums) > 1:
        lines = "\n".join(f"  - {a['id']} ({a.get('assetCount', '?')} assets)" for a in albums)
        raise FatalError(f"Plusieurs albums source nommés « {name} » :\n{lines}")
    return albums[0]


def resolve_target_ids(dst, assets, src_prefix, dst_prefix):
    mapping, failures = {}, []
    for asset in assets:
        src_path = asset.get("originalPath", "")
        dst_path = map_path(src_path, src_prefix, dst_prefix)
        if dst_path is None:
            failures.append((src_path, "préfixe source inattendu"))
            continue
        dst_id = dst.find_asset_by_path(dst_path)
        if dst_id is None:
            failures.append((src_path, "introuvable côté cible"))
        else:
            mapping[asset["id"]] = dst_id
    return mapping, failures


def resolve_cover(src, cover_id, assets, mapping, dst, src_prefix, dst_prefix):
    if not cover_id:
        return None, None
    if cover_id in mapping:
        return mapping[cover_id], None
    known = next((a for a in assets if a["id"] == cover_id), None)
    if known is None:
        known = src.call("GET", f"/assets/{cover_id}")
    src_path = known.get("originalPath", "")
    dst_path = map_path(src_path, src_prefix, dst_prefix)
    dst_id = dst.find_asset_by_path(dst_path) if dst_path else None
    if dst_id is None:
        return None, src_path
    return dst_id, None


def migrate(args):
    src = Immich(args.src_url, args.src_key, "Source")
    dst = Immich(args.dst_url, args.dst_key, "Cible")

    src_album = pick_source_album(src, args.album)
    src_info = src.call("GET", f"/albums/{src_album['id']}")
    assets = src.album_assets(src_info)

    mapping, failures = resolve_target_ids(dst, assets, args.src_prefix, args.dst_prefix)

    dst_albums = dst.find_albums(args.album)
    if len(dst_albums) > 1:
        lines = "\n".join(f"  - {a['id']}" for a in dst_albums)
        raise FatalError(f"Plusieurs albums cible nommés « {args.album} » :\n{lines}")
    dst_album = dst_albums[0] if dst_albums else None

    existing = set()
    if dst_album:
        existing = {a["id"] for a in dst.album_assets(dst_album)}
    wanted = list(dict.fromkeys(mapping.values()))
    to_add = [i for i in wanted if i not in existing]
    already = len(wanted) - len(to_add)

    cover_id, cover_missing = resolve_cover(
        src, src_info.get("albumThumbnailAssetId"), assets, mapping, dst, args.src_prefix, args.dst_prefix
    )
    desired = {"description": src_info.get("description") or ""}
    if src_info.get("order"):
        desired["order"] = src_info["order"]
    if "isActivityEnabled" in src_info:
        desired["isActivityEnabled"] = src_info["isActivityEnabled"]
    if cover_id:
        desired["albumThumbnailAssetId"] = cover_id

    if not args.dry_run:
        if dst_album is None:
            dst_album = dst.call(
                "POST", "/albums",
                body={"albumName": args.album, "description": desired["description"], "assetIds": to_add},
            )
        elif to_add:
            res = dst.call("PUT", f"/albums/{dst_album['id']}/assets", body={"ids": to_add})
            refused = [r for r in res if not r.get("success") and r.get("error") != "duplicate"]
            for r in refused:
                failures.append((r["id"], f"refusé par la cible ({r.get('error')})"))
            to_add = [i for i in to_add if i not in {r["id"] for r in refused}]
        diff = {k: v for k, v in desired.items() if dst_album.get(k) != v}
        if diff:
            dst.call("PATCH", f"/albums/{dst_album['id']}", body=diff)

    print_report(args, len(assets), len(to_add), already, failures, dst_album is not None, cover_missing)
    return EXIT_FAILURES if failures else EXIT_OK


def print_report(args, total, added, already, failures, exists, cover_missing):
    tag = "[DRY-RUN] " if args.dry_run else ""
    verb = "Ajoutés" if not args.dry_run else "Seraient ajoutés"
    action = "FUSION" if exists else "CRÉATION"
    print(f"{tag}Album « {args.album} »")
    print(f"  Action album cible : {action}")
    print(f"  Source             : {total} assets")
    print(f"  {verb:<18} : {added}")
    print(f"  Déjà présents      : {already}")
    print(f"  Échecs             : {len(failures)}")
    for path, reason in failures:
        print(f"    - {path}  ({reason})")
    if cover_missing:
        print(f"  Couverture introuvable côté cible, ignorée : {cover_missing}")
    if args.dry_run:
        print("  Aucune écriture effectuée.")


def main():
    args = parse_args()
    try:
        apply_config(args)
        fill_missing(args)
        args.src_url = normalize_url(args.src_url)
        args.dst_url = normalize_url(args.dst_url)
        return migrate(args)
    except FatalError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return EXIT_FATAL
    except KeyboardInterrupt:
        print("Interrompu.", file=sys.stderr)
        return EXIT_FATAL


if __name__ == "__main__":
    sys.exit(main())
