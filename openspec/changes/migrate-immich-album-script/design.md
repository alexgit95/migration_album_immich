## Context

Deux instances Immich lisent les mêmes fichiers du NAS via des bibliothèques externes. Seul le point de montage diffère : `/media/nas/<chemin>` en source, `/mnt/synology_photos/<chemin>` en cible. Le `originalPath` d'un asset permet donc de le retrouver d'une instance à l'autre. Le script tourne sur un Raspberry Pi où rien ne doit être installé en plus de Python 3. Volume : 1000 assets maximum par album, usage unique.

## Goals / Non-Goals

**Goals:**
- Un seul fichier Python 3, stdlib uniquement (`urllib`, `argparse`, `json`, `getpass`).
- Migration d'un album par nom, avec fusion si l'album cible existe.
- Dry-run fidèle (mêmes lectures que le réel, aucune écriture).
- Rapport clair : ajoutés, déjà présents, échecs nommés.

**Non-Goals:**
- Partage avec des utilisateurs, liens publics, commentaires et activités.
- HTTPS auto-signé (les instances sont en HTTP).
- Performance au-delà de 1000 assets : pas de cache, pas de parallélisme.
- Migration de plusieurs albums en un appel.

## Decisions

- **Client HTTP en `urllib`** plutôt que `requests` : aucune installation sur le Pi. Un petit helper unique ajoute l'en-tête `x-api-key`, encode le JSON, décode les erreurs HTTP en exception lisible.
- **Matching par `POST /search/metadata` avec `originalPath`**, un appel par asset. Alternative écartée : indexer toute la cible (lourd en mémoire) ou chercher par `originalFileName` (collisions). Le résultat n'est retenu que si un asset a exactement le chemin attendu ; sinon l'asset est un échec "introuvable". La correspondance exacte est à vérifier au premier test.
- **Substitution de préfixe** : `--src-prefix` (défaut `/media/nas`) remplacé par `--dst-prefix` (défaut `/mnt/synology_photos`). Un chemin qui ne commence pas par le préfixe source est un échec "préfixe inattendu".
- **Résolution de l'album** : `GET /albums?name=...` côté source ; 0 résultat ou plusieurs résultats font échouer le script (liste des candidats pour les homonymes). Même requête côté cible pour détecter la fusion.
- **Création / fusion** : album cible absent, `POST /albums` avec nom, description et `assetIds`. Présent, `PUT /albums/{id}/assets`, dont la réponse par ID distingue ajouté et déjà présent. Dans les deux cas, `PATCH /albums/{id}` applique ordre, activité, couverture si les valeurs diffèrent.
- **Couverture** : l'asset de couverture source est résolu par le même mécanisme de chemin ; introuvable, il est ignoré et signalé.
- **Un seul chemin de code pour le dry-run** : un drapeau court-circuite les appels d'écriture ; le rapport est produit par la même fonction en changeant le libellé (`[DRY-RUN]`).
- **Prompts interactifs** : après `argparse` (champs obligatoires non `required=True`), les valeurs manquantes sont demandées avant tout appel réseau. Clés via `getpass`, valeur vide redemandée. Si l'entrée standard n'est pas un terminal, échec immédiat listant les arguments manquants.
- **Normalisation des URL** : ajout de `http://` si absent, retrait du `/` final.
- **Code de sortie** : 0 si aucun échec, 1 si au moins un asset en échec, 2 pour une erreur d'usage ou d'API fatale.
- **Version** : constante `__version__` dans le script, exposée par `--version`, alignée sur `CHANGELOG.md` (SemVer, départ `0.1.0`).
- **Documentation** : `README.md` en français (usage, création des clés API via Paramètres du compte, Clés API, permissions) et `CHANGELOG.md` au format Keep a Changelog.

## Risks / Trade-offs

- [La recherche `originalPath` pourrait être partielle ou sensible à la casse] → vérifier au premier test sur un album réel ; filtrer côté script sur l'égalité exacte du chemin retourné.
- [Bibliothèque cible pas encore scannée : photos absentes] → rapportées comme échecs, relance possible après le scan ; le script est idempotent grâce à "déjà présent".
- [Clé API passée en argument visible dans `ps` et l'historique] → README recommande de laisser le prompt masqué pour les clés.
- [Un appel de recherche par asset est lent] → acceptable pour 1000 assets.
- [Écrasement de l'ordre et de la description de l'album cible en fusion] → comportement voulu ("on copie tout") ; le dry-run l'affiche.
