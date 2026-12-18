## ADDED Requirements

### Requirement: Paramètres en arguments
Le script SHALL accepter `--album`, `--src-url`, `--src-key`, `--dst-url`, `--dst-key`, `--src-prefix`, `--dst-prefix`, `--dry-run` et `--version`, et MUST NOT lire de variable d'environnement ni de fichier de configuration.

#### Scenario: Tous les arguments fournis
- **WHEN** tous les arguments obligatoires sont passés
- **THEN** le script démarre sans poser de question

#### Scenario: Version
- **WHEN** le script est lancé avec `--version`
- **THEN** il affiche la version et se termine

### Requirement: Prompt interactif pour les valeurs manquantes
Le script SHALL demander par prompt interactif chaque argument obligatoire absent (album, URLs, clés), avant tout appel réseau, avec saisie masquée pour les clés API, et MUST redemander une valeur vide.

#### Scenario: Argument manquant
- **WHEN** `--dst-key` n'est pas fourni et l'entrée est un terminal
- **THEN** le script demande la clé cible avec saisie masquée

#### Scenario: Valeur vide
- **WHEN** l'utilisateur valide une valeur vide
- **THEN** le script redemande la valeur

#### Scenario: Sans terminal
- **WHEN** des arguments obligatoires manquent et l'entrée n'est pas un terminal
- **THEN** le script échoue avec la liste des arguments manquants et le code 2

### Requirement: Normalisation des URL
Le script SHALL ajouter `http://` aux URL sans schéma et retirer le `/` final.

#### Scenario: URL sans schéma
- **WHEN** l'URL saisie est `192.168.1.10:2283/`
- **THEN** le script utilise `http://192.168.1.10:2283`

### Requirement: Codes de sortie
Le script SHALL retourner 0 en cas de succès complet, 1 si au moins un asset est en échec, et 2 en cas d'erreur d'usage ou d'erreur d'API fatale.

#### Scenario: Erreur d'authentification
- **WHEN** l'API répond 401 ou 403
- **THEN** le script affiche un message explicite mentionnant la clé ou ses permissions et retourne 2
