## Why

Migrer un album d'une instance Immich vers une autre est manuel et fastidieux. Les deux instances lisent les mêmes fichiers du NAS via des bibliothèques externes, avec des points de montage différents (`/media/nas` en source, `/mnt/synology_photos` en cible) : le chemin de fichier permet donc de retrouver chaque photo d'une instance à l'autre et d'automatiser la migration.

## What Changes

- Ajout d'un script Python 3 unique (stdlib seule, rien à installer sur le Raspberry Pi) `migrate_album.py`.
- Le script lit un album source par son nom, retrouve chaque asset côté cible par `originalPath` (avec substitution de préfixe), crée l'album cible s'il n'existe pas ou fusionne dans l'album existant.
- Copie du nom, de la description, de l'ordre, de la couverture, de l'option d'activité et des assets.
- Mode `--dry-run` qui n'écrit rien et affiche ce qui serait créé, ajouté ou en erreur.
- Rapport final : nombre d'assets ajoutés, déjà présents, en échec, et chemins des fichiers en échec.
- Tous les paramètres passent en arguments ; les arguments obligatoires manquants sont demandés par prompt interactif (clés API en saisie masquée).
- Ajout d'un `README.md` en français (usage, création des clés API Immich et permissions) et d'un `CHANGELOG.md` (Keep a Changelog, SemVer, départ en `0.1.0`), avec la version exposée dans le script (`--version`).
- Hors périmètre : partage avec des utilisateurs, liens publics, commentaires et activités, HTTPS auto-signé.

## Capabilities

### New Capabilities
- `album-migration`: migration d'un album entre deux instances Immich par correspondance de chemin, avec dry-run et rapport.
- `cli-interface`: arguments, prompts interactifs pour les valeurs manquantes, version, codes de sortie.
- `project-documentation`: README d'utilisation (dont création des clés API) et CHANGELOG versionné.

### Modified Capabilities

## Impact

- Nouveaux fichiers : `migrate_album.py`, `README.md`, `CHANGELOG.md`.
- API Immich utilisées : `GET /albums`, `GET /albums/{id}`, `POST /search/metadata`, `POST /albums`, `PATCH /albums/{id}`, `PUT /albums/{id}/assets`.
- Permissions de clé API : source `album.read` ; cible `asset.read`, `album.read`, `album.create`, `album.update`, `albumAsset.create`.
- Aucune dépendance externe ; volume visé : jusqu'à 1000 assets, usage unique.
