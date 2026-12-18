# migrate_album

Script Python unique pour migrer un album d'une instance Immich vers une autre. Les deux instances lisent les mêmes fichiers du NAS avec des points de montage différents ; le script retrouve chaque photo par son chemin (`/media/nas/...` en source devient `/mnt/synology_photos/...` en cible).

## Prérequis

- Python 3.8 ou plus récent (aucun paquet à installer).
- Les deux instances Immich accessibles en HTTP depuis la machine qui lance le script.
- Une clé API par instance (voir ci-dessous).
- Les photos de la cible doivent déjà être scannées par Immich (bibliothèque externe).

## Créer les clés API

À faire sur chaque instance (source et cible) :

1. Ouvrir l'interface web et se connecter.
2. Cliquer sur l'avatar en haut à droite, puis **Paramètres du compte** (Account Settings).
3. Ouvrir la section **Clés API** (API Keys), puis **Nouvelle clé API**.
4. Donner un nom (par exemple `migration-album`) et cocher les permissions ci-dessous.
5. Valider et copier la clé tout de suite : elle n'est affichée qu'une fois.

Raccourci : `http://<instance>/user-settings?isOpen=api-keys`.

| Instance | Permissions à cocher |
|---|---|
| Source | `album.read`, `asset.read` |
| Cible | `asset.read`, `album.read`, `album.create`, `album.update`, `albumAsset.create` |

`asset.read` est obligatoire sur les deux instances : le script lit les photos de l'album source et recherche les photos sur la cible via `/search/metadata`. Sans elle, l'API répond « missing permission asset.read ». Il faut créer une nouvelle clé (les permissions d'une clé existante ne se modifient pas toujours) ou en cocher toutes les permissions.

## Utilisation

Toujours commencer par un dry-run :

```bash
python3 migrate_album.py --album "Vacances 2023" \
  --src-url http://192.168.1.10:2283 --src-key <clé_source> \
  --dst-url http://192.168.1.20:2283 --dst-key <clé_cible> \
  --dry-run
```

Puis relancer la même commande sans `--dry-run` pour effectuer la migration.

### Arguments

| Argument | Obligatoire | Description |
|---|---|---|
| `--album` | oui | Nom exact de l'album |
| `--src-url` | oui | URL de l'instance source (`http://` ajouté si absent) |
| `--src-key` | oui | Clé API source |
| `--dst-url` | oui | URL de l'instance cible |
| `--dst-key` | oui | Clé API cible |
| `--src-prefix` | non | Préfixe des chemins source (défaut `/media/nas`) |
| `--dst-prefix` | non | Préfixe des chemins cible (défaut `/mnt/synology_photos`) |
| `--config` | non | Fichier `.properties` contenant les paramètres |
| `--dry-run` | non | Lit tout, n'écrit rien |
| `--version` | non | Affiche la version |

### Fichier de configuration

Tous les paramètres peuvent être placés dans un fichier `.properties` :

```bash
cp migration.properties.example migration.properties
# éditer le fichier, puis :
python3 migrate_album.py --config migration.properties
```

Clés acceptées : `album`, `src-url`, `src-key`, `dst-url`, `dst-key`, `src-prefix`, `dst-prefix`, `dry-run` (`true`/`false`). Les lignes commençant par `#` sont ignorées. Un argument de la ligne de commande prime sur le fichier, et ce qui manque encore est demandé au clavier. `migration.properties` est ignoré par git ; les clés API y sont en clair, protégez le fichier (`chmod 600`).

### Prompts

Les arguments obligatoires absents sont demandés au clavier. Les clés sont saisies sans affichage : c'est la méthode recommandée, car une clé passée en argument reste visible dans `ps` et dans l'historique du shell. Sans terminal (cron, pipe), le script échoue en listant les arguments manquants.

## Comportement

- Album cible absent : il est créé. Album cible existant : fusion (les photos déjà présentes sont comptées à part).
- Copié : nom, description, ordre, option d'activité, couverture, photos.
- Non copié : partage avec des utilisateurs, liens publics, commentaires et activités.
- Un album source portant un nom en double, ou introuvable, arrête le script.
- Les photos introuvables côté cible sont ignorées et listées dans le rapport.

## Exemple de rapport

```
[DRY-RUN] Album « Vacances 2023 »
  Action album cible : CRÉATION
  Source             : 142 assets
  Seraient ajoutés   : 138
  Déjà présents      : 0
  Échecs             : 4
    - /media/nas/2023/08/IMG_0412.jpg  (introuvable côté cible)
  Aucune écriture effectuée.
```

## Codes de sortie

| Code | Signification |
|---|---|
| 0 | Succès complet |
| 1 | Au moins une photo en échec |
| 2 | Erreur d'usage, de connexion ou d'API (clé refusée, album introuvable ou en double) |

## Limites

- Prévu pour des albums de 1000 photos au plus, en usage ponctuel : une recherche par photo, sans cache.
- HTTP uniquement (pas d'option pour les certificats auto-signés).
- Voir [CHANGELOG.md](CHANGELOG.md) pour l'historique des versions.
