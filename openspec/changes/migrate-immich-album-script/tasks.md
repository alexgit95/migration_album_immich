## 1. Squelette et CLI

- [x] 1.1 Créer `migrate_album.py` avec `__version__ = "0.1.0"`, `argparse` (`--album`, `--src-url`, `--src-key`, `--dst-url`, `--dst-key`, `--src-prefix`, `--dst-prefix`, `--dry-run`, `--version`)
- [x] 1.2 Implémenter les prompts interactifs pour les arguments obligatoires manquants (`getpass` pour les clés, redemande si vide, échec code 2 sans terminal)
- [x] 1.3 Normaliser les URL (ajout `http://`, retrait du `/` final)

## 2. Client API Immich

- [x] 2.1 Écrire le helper HTTP `urllib` (en-tête `x-api-key`, JSON, erreurs 401/403/autres explicites)
- [x] 2.2 Implémenter la recherche d'album par nom (`GET /albums?name=`) et la lecture d'un album (`GET /albums/{id}`)
- [x] 2.3 Implémenter la recherche d'asset par chemin (`POST /search/metadata`, filtre sur égalité exacte de `originalPath`)

## 3. Logique de migrationfais e

- [x] 3.1 Résoudre l'album source (échec si introuvable ou homonymes, avec liste des candidats)
- [x] 3.2 Substituer le préfixe et résoudre chaque asset côté cible, en collectant les échecs (introuvable, préfixe inattendu)
- [x] 3.3 Créer l'album cible (`POST /albums`) ou fusionner (`PUT /albums/{id}/assets`) en distinguant ajoutés et déjà présents
- [x] 3.4 Appliquer description, ordre, activité et couverture (`PATCH /albums/{id}`), signaler une couverture introuvable
- [x] 3.5 Ajouter le mode `--dry-run` sur le même chemin de code, sans écriture

## 4. Rapport et codes de sortie

- [x] 4.1 Produire le rapport (source, ajoutés, déjà présents, échecs avec chemins, libellé `[DRY-RUN]`)
- [x] 4.2 Retourner les codes de sortie 0, 1 et 2

## 5. Documentation et version

- [x] 5.1 Rédiger `README.md` en français (prérequis, usage, exemple de rapport, codes de sortie, limites)
- [x] 5.2 Documenter dans le README la création des clés API sur chaque instance et les permissions requises
- [x] 5.3 Créer `CHANGELOG.md` (Keep a Changelog, SemVer) avec l'entrée `0.1.0` alignée sur `--version`

## 6. Vérification

- [ ] 6.1 Tester le dry-run sur un album réel et vérifier que la recherche `originalPath` est bien exacte
- [ ] 6.2 Tester la migration réelle (création puis relance en fusion) et contrôler le rapport
