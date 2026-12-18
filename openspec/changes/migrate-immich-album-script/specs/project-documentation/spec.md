## ADDED Requirements

### Requirement: README en français
Le dépôt SHALL contenir un `README.md` en français décrivant les prérequis, l'usage (arguments, prompts, dry-run puis exécution réelle), un exemple de rapport, les codes de sortie et les limites connues.

#### Scenario: Utilisateur découvrant l'outil
- **WHEN** un utilisateur lit le README
- **THEN** il peut lancer un dry-run puis une migration sans consulter d'autre document

### Requirement: Procédure de création des clés API
Le README SHALL expliquer comment créer une clé API sur chaque instance Immich (Paramètres du compte, Clés API, nouvelle clé) et lister les permissions requises : source `album.read`, `asset.read` ; cible `asset.read`, `album.read`, `album.create`, `album.update`, `albumAsset.create`.

#### Scenario: Création des clés
- **WHEN** l'utilisateur suit la procédure du README
- **THEN** il obtient une clé source et une clé cible avec les permissions minimales nécessaires

### Requirement: CHANGELOG versionné
Le dépôt SHALL contenir un `CHANGELOG.md` au format Keep a Changelog avec versionnement SemVer, et la version du script MUST correspondre à la dernière entrée publiée.

#### Scenario: Première version
- **WHEN** la première version est livrée
- **THEN** le CHANGELOG contient une entrée `0.1.0` et `--version` affiche `0.1.0`
