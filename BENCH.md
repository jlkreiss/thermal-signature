# Raccordement et essai / Hardware acceptance

Module MLX90640 étroit (55° × 35°) sur Pico RP2040 non-W. Alimentation Pico par USB. Sur un module explicitement compatible 3,3 V : VIN → 3V3 OUT (36), GND → GND, SDA → GP4 (6), SCL → GP5 (7). Employer les résistances de tirage du module à 3,3 V, ou les ajouter si absentes. Fixer la caméra vers une tasse mate à environ 20 cm ; pas de vitre interposée.

## Acquisition
Le firmware est un candidat non compilé pour la cible ARM dans ce dossier. Dépendances externes : Pico SDK et [bibliothèque Melexis](https://github.com/melexis/mlx90640-library/tree/f6be7ca1d4a55146b705f3d347f84b773b29cc86) (Apache-2.0, non redistribuée dans ce ZIP). Une fois les deux présentes, configurer :

    cmake -S firmware -B build -DPICO_BOARD=pico -DMELEXIS_DIR=/chemin/mlx90640-library
    cmake --build build

Le module émet du JSONL par USB. Il numérote les tentatives et date l’observation du signal de disponibilité, pas l’intégration physique exacte. Les erreurs interrompent le rapprochement des sous-images. Le réglage du capteur est 2 sous-images/s en damier, soit environ 1 image entière/s. Un capteur signalant des pixels défectueux à l’usine est refusé pour ce premier banc, en attendant une correction validée. Les valeurs d’émissivité et de température réfléchie en CMake sont provisoires : documenter ou calibrer sur le montage, ne pas s’en servir pour promettre une précision absolue.

## Première validation d’atelier
1. Un enregistrement continu sur cible immobile, avec contrôle d’orientation et de trames manquantes ; noter le module, le micrologiciel, les réglages, l’optique, le cadrage et la température ambiante. Vérifier le brouillage en provoquant un déplacement et une interruption USB ; ne pas recoller plusieurs sessions.
2. Sur une même tasse mate avec la même masse d’eau et la même température initiale, alterner témoin, flux d’air de gauche et flux de droite. Trois répétitions par condition comme première expérience, pas comme validation statistique. Noter les reflets et les images rejetées.
3. On poursuit si les différences changent de signe avec le souffle et dépassent la variation du témoin, sans fabriquer de contrastes lors de déplacements délibérés. Sinon, corriger la géométrie ou le traitement, pas la promesse.
