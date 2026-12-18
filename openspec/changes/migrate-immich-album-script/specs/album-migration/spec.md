## ADDED Requirements

### Requirement: Résolution de l'album source
Le script SHALL retrouver l'album source par son nom exact sur l'instance source, et MUST échouer si aucun album ou plusieurs albums portent ce nom.

#### Scenario: Album unique trouvé
- **WHEN** un seul album source porte le nom demandé
- **THEN** le script charge cet album et la liste de ses assets

#### Scenario: Album introuvable
- **WHEN** aucun album source ne porte le nom demandé
- **THEN** le script s'arrête avec un message d'erreur et un code de sortie 2

#### Scenario: Albums homonymes
- **WHEN** plusieurs albums source portent le nom demandé
- **THEN** le script s'arrête avec un code de sortie 2 et liste les candidats (identifiant, nombre d'assets)

### Requirement: Correspondance des assets par chemin
Le script SHALL retrouver chaque asset sur la cible en remplaçant le préfixe source du `originalPath` (défaut `/media/nas`) par le préfixe cible (défaut `/mnt/synology_photos`) et en cherchant l'asset dont le chemin est exactement égal.

#### Scenario: Asset retrouvé
- **WHEN** l'asset source a pour chemin `/media/nas/2023/IMG_01.jpg` et la cible contient `/mnt/synology_photos/2023/IMG_01.jpg`
- **THEN** l'identifiant cible est retenu pour l'ajout à l'album

#### Scenario: Asset introuvable
- **WHEN** aucun asset cible n'a le chemin attendu
- **THEN** l'asset est ignoré et enregistré comme échec avec son chemin source

#### Scenario: Préfixe inattendu
- **WHEN** le chemin source ne commence pas par le préfixe source
- **THEN** l'asset est enregistré comme échec avec son chemin source

### Requirement: Création ou fusion de l'album cible
Le script SHALL créer l'album cible s'il n'existe pas, et fusionner les assets dans l'album existant du même nom sinon.

#### Scenario: Album cible absent
- **WHEN** aucun album cible ne porte le nom demandé
- **THEN** le script crée l'album avec le nom, la description et les assets retrouvés

#### Scenario: Album cible existant
- **WHEN** un album cible porte déjà le nom demandé
- **THEN** le script ajoute les assets retrouvés à cet album sans le recréer et compte les assets déjà présents à part

### Requirement: Copie des métadonnées de l'album
Le script SHALL copier sur l'album cible le nom, la description, l'ordre, l'option d'activité et la couverture de l'album source.

#### Scenario: Couverture retrouvée
- **WHEN** l'asset de couverture source existe sur la cible
- **THEN** il devient la couverture de l'album cible

#### Scenario: Couverture introuvable
- **WHEN** l'asset de couverture source est introuvable sur la cible
- **THEN** la couverture n'est pas modifiée et le fait est signalé dans le rapport

### Requirement: Mode dry-run
Le script SHALL, avec `--dry-run`, effectuer toutes les lectures mais aucune écriture sur la cible, et afficher ce qui serait créé ou ajouté et ce qui serait en erreur.

#### Scenario: Dry-run sans écriture
- **WHEN** le script est lancé avec `--dry-run`
- **THEN** aucun album n'est créé ni modifié, et le rapport indique l'action prévue (création ou fusion), les assets à ajouter et les échecs

### Requirement: Rapport final
Le script SHALL afficher le nombre d'assets source, ajoutés, déjà présents et en échec, ainsi que le chemin de chaque asset en échec, et MUST retourner le code 1 si au moins un asset est en échec.

#### Scenario: Migration avec échecs
- **WHEN** 4 assets sur 142 sont introuvables
- **THEN** le rapport affiche 138 ajoutés, 4 échecs avec leurs chemins, et le code de sortie est 1

#### Scenario: Migration complète
- **WHEN** tous les assets sont ajoutés
- **THEN** le rapport affiche zéro échec et le code de sortie est 0
