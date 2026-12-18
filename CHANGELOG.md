# Changelog

Format basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versionnement [SemVer](https://semver.org/lang/fr/).

## [Unreleased]

## [0.2.1] - 2026-12-18

### Corrigé
- Documentation : la clé API source requiert aussi la permission `asset.read`.

## [0.2.0] - 2026-12-18

### Ajouté
- Option `--config` pour lire les paramètres depuis un fichier `.properties` (`clé=valeur`) ; les arguments en ligne de commande priment, les valeurs encore manquantes sont demandées au clavier.
- Fichier `migration.properties.example`.

### Modifié
- Le fichier de configuration est désormais supporté (il était exclu en 0.1.0).

## [0.1.0] - 2026-12-18

### Ajouté
- Migration d'un album Immich par nom, avec correspondance des photos par chemin de fichier et substitution de préfixe.
- Création de l'album cible ou fusion s'il existe déjà.
- Copie de la description, de l'ordre, de l'option d'activité et de la couverture.
- Mode `--dry-run` sans écriture.
- Rapport final (ajoutés, déjà présents, échecs avec chemins) et codes de sortie 0, 1 et 2.
- Prompts interactifs pour les arguments obligatoires manquants, clés API en saisie masquée.
- Option `--version`.
- README en français avec la procédure de création des clés API.
