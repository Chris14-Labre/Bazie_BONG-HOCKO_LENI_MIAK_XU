# Interface du nœud ROS 2 `sfm_uio` (J2)

**Statut : version figée (5 décembre 2026, option 1).** Une fois figée, cette fiche n'est plus modifiée avant la fin du projet. Les éléments hors figement sont listés en fin de fiche, sous « À venir ».

Ce qui est figé : l'entrée `/sfm/uio/input`, la sortie `/sfm/uio/estimate`, le message `DepthEstimate` et les paramètres. Ce qui ne l'est pas : les topics Tello et Vicon, et les sorties `velocity` et `request`.

## Rôle du nœud

Le nœud reçoit la position du point suivi dans l'image et les commandes de mouvement, lance l'observateur à entrée inconnue, et publie l'estimation de la profondeur inverse χ = 1/Z et de la profondeur Z.

## Entrées (figées)

| Topic | Contenu | Format |
|---|---|---|
| `/sfm/uio/input` | position (x, y), vitesse d'avance vz, rotations wx, wy, wz | `std_msgs/Float64MultiArray`, 6 valeurs dans l'ordre [x, y, vz, wx, wy, wz] |

Le topic est remappable dans le fichier de lancement.

## Sorties (figées)

| Topic | Rôle |
|---|---|
| `/sfm/uio/estimate` | estimation de profondeur, message `DepthEstimate` |

## Message `DepthEstimate` (figé)

| Champ | Type | Signification |
|---|---|---|
| `header` | std_msgs/Header | horodatage et repère |
| `method` | string | nom de la méthode (ici `uio`) |
| `ids` | int32[] | identifiants des points suivis (vide pour l'instant) |
| `x`, `y` | float64 | coordonnées normalisées du point dans l'image |
| `chi` | float64 | inverse de la profondeur estimée (m⁻¹) |
| `z` | float64 | profondeur estimée (m) |
| `p` | float64 | variable de séquencement (non utilisée, 0) |
| `sigma_z` | float64 | incertitude sur z (non calculée, 0) |
| `valid` | bool | vrai si |z| < 50 m et ∫c ≥ `seuil_excitation` |
| `excitation_name` | string | `lacet` (rotation en lacet), `recul`, `approche`, `translation` |
| `excitation` | float64 | valeur courante de l'indicateur ∫c |

Règle de `excitation_name` : lacet si |wy| est non nul ; sinon recul si vz < 0, approche si vz > 0 ; sinon translation.

## Paramètres (`config/params.yaml`, figés)

| Paramètre | Valeur de départ | Rôle |
|---|---|---|
| `chi0` | 0,5 m⁻¹ | valeur initiale de χ, soit Ẑ(0) = 2 m |
| `Ks` | 0 | gain de correction du biais image (0 : pas de correction) |
| `frequence` | 30 Hz | fréquence maximale de publication |
| `seuil_integrale_c` | 2 | seuil de ∫c du protocole, non appliqué à `valid` (décision ouverte, voir ci-dessous) |
| `seuil_excitation` | 0 | seuil de ∫c appliqué à `valid` |
| `filtre_derivee` | 0,05 s | constante de temps de la dérivation (utilisée hors ligne, pas dans le nœud) |
| `duree_prediction_max` | 1,0 s | durée maximale entre deux mesures, au-delà la mesure est ignorée |
| `retard_image` | 0 s | retard entre image et télémétrie, à estimer par intercorrélation (non utilisé à ce stade) |
| `integrateur` | rk4 | méthode d'intégration (fixe dans `observateur.py`) |

## Points ouverts (ne modifient pas le figement)

- **Seuil de validité ∫c** : le protocole indique 2, mais les simulations donnent ∫c entre 0,1 et 0,26. Une validité à 2 ne serait jamais atteinte. À trancher par l'équipe.
- **`retard_image`** : à estimer après la première session d'enregistrement.
- **`sigma_z`** : définition à fixer.
- **Valeurs initiales** de `chi0` et `Ks` : à confirmer après la campagne.

## À venir (hors figement)

Ces éléments ne sont pas implémentés ou dépendent d'informations extérieures.

| Topic | Statut |
|---|---|
| `/tello/image_raw`, `/tello/camera_info`, `/tello/imu`, `/tello/velocity`, `/tello/cmd` | types de messages à confirmer avec le pilote Tello ; à connecter par remappage |
| `/vicon/tello/pose`, `/vicon/cible/pose` | vérité terrain hors ligne ; types à confirmer |
| `/sfm/uio/velocity` (vitesses latérales vx, vy) | non implémenté : l'observateur ne reconstruit pas vx et vy |
| `/sfm/uio/request` (réinitialisation de l'estimée) | non implémenté |
