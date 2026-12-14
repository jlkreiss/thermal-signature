# Empreinte thermique · Thermal Signature
**Dossier expérimental v0.4 — non prototypé.** Un projet du TRM Open Hardware Studio par [The Rebel Marketer](https://therebelmarketer.jlkreiss.com).

Une tasse ne refroidit pas toujours pareil partout. Le banc compare deux zones de sa paroi en infrarouge, là où une moyenne pourrait masquer une asymétrie. Il ne voit pas la température au cœur de la boisson.

- [Banc, raccordement et essai](BENCH.md) : MLX90640 et Pico.
- [Firmware candidat](firmware/capture_pico.c) : données numérotées par USB, sans réseau. Aucun binaire ARM ou essai physique validé.
- [Analyseur hors ligne](analyze.py) et [exemple](example-synthetic.jsonl) : assemble des lectures complémentaires, compare gauche/droite et signale les mouvements détectables.
- [Protocole des données et limites de l’analyse](ANALYZER.md).

### Reproduire sur ordinateur
    python3 -m unittest -v
    python3 analyze.py example-synthetic.jsonl
    cc -std=c11 -Wall -Wextra -Werror -I firmware firmware/wire.c tests/wire_fixture.c -lm -o /tmp/thermal-wire
    /tmp/thermal-wire > /tmp/thermal-example.jsonl
    python3 analyze.py /tmp/thermal-example.jsonl

Le test d’intégration est le passage du flux JSON émis par le code C au programme Python. Rien dans ces essais ne valide la précision, le montage sur Pico ou le comportement sur une vraie tasse. Le montage reste à compiler et tester sur le matériel cible.

**EN:** An experimental infrared cup-cooling bench, with candidate Pico acquisition, offline analysis and a reproducible synthetic demo. Surface temperatures only. No physical prototype or target firmware build verified. 

Licences : [MIT](LICENSE-MIT.txt) pour notre logiciel et ses tests ; [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.txt) pour la documentation et les exemples synthétiques ; [CERN-OHL-S-2.0](LICENSE-CERN-OHL-S-2.0.txt) pour le raccordement matériel proposé.
