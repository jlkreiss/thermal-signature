# Empreinte thermique / Thermal Signature
Offline frame-assembly bench v0.3 • TRM Open Hardware Studio

Ce logiciel traite des demi-images déjà converties en degrés Celsius. Il ne communique pas encore avec le Pico ou le MLX90640, et n'est pas un étalonnage ni un détecteur de déplacement garanti. Aucune mesure ou validation physique.

## Entrée
Un enregistrement JSON par ligne, sans compte ni réseau. Chaque enregistrement contient :
- seq : index consécutif de la sous-image, avec les pertes signalées par un saut ;
- t_ms : temps monotone de capture (pas l'heure de lecture USB), entier, en millisecondes ;
- parity : 0 ou 1, mode damier, correspondant ici à (x+y)%2 ;
- pixels_c : exactement 384 nombres finis et calibrés, les sites de cette parité en ordre y puis x, indices à partir de zéro, 32 × 24. Vérifier l'orientation et l'association des parités lors de l'intégration du pilote.

## Démo synthétique
    python3 -m unittest -v
    python3 analyze.py example-synthetic.jsonl > results.csv

Le fichier d'exemple contient un témoin, deux contrastes inversés et une paire avec déplacement. Une ligne OK contient leurs médianes et la différence droite − gauche. Une erreur de qualité laisse les mesures vides. Les réglages de l'exemple (seuil chaud 35 °C, déplacement de 1,5 px, deux zones fixes) exigent un cadrage et un contraste adaptés ; ils peuvent manquer un déplacement ou confondre un changement du contour chaud avec un mouvement. Refaire le repérage avant un autre montage ou une autre tasse. Le logiciel n'invente aucune valeur pour remplacer une moitié manquante.

Le pilote matériel, l'ordre de la matrice réelle, les thermogrammes et le seuil de mouvement ne sont pas validés. N'interpréter aucune de ces données fictives comme la température d'une vraie tasse ou comme une preuve physique.

EN: This offline prototype reconstructs full chess-mode frames from consecutive complementary calibrated subpages and compares two fixed regions. It includes a synthetic fixture and a CSV example. It does not initialize, acquire from, or validate real hardware.
