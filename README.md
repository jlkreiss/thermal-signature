# Thermal Signature · Empreinte thermique

[Lire en français](README.fr.md)

**Experimental v0.4 package. No physical prototype.** A TRM Open Hardware Studio project from [The Rebel Marketer](https://therebelmarketer.jlkreiss.com).

A cup doesn’t always cool evenly. The infrared bench compares two areas of its surface, where an average could hide uneven cooling. It does not measure the temperature at the centre of the drink.

- [Bench, wiring and test protocol](BENCH.md): MLX90640 and Pico.
- [Candidate firmware](firmware/capture_pico.c): numbered readings over USB, no network. No verified ARM build or hardware test.
- [Offline analyser](analyze.py) and [example](example-synthetic.jsonl): assemble complementary readings, compare left and right, and flag detectable movement.
- [Data protocol and analysis limits](ANALYZER.md).

### Reproduce on a computer
    python3 -m unittest -v
    python3 analyze.py example-synthetic.jsonl
    cc -std=c11 -Wall -Wextra -Werror -I firmware firmware/wire.c tests/wire_fixture.c -lm -o /tmp/thermal-wire
    /tmp/thermal-wire > /tmp/thermal-example.jsonl
    python3 analyze.py /tmp/thermal-example.jsonl

The integration test passes JSON emitted by the C program to the Python analyser. These tests do not validate accuracy, the Pico setup or performance on a real cup. The firmware still needs to be built and tested on the target hardware.

Licences: [MIT](LICENSE-MIT.txt) for our software and tests; [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.txt) for documentation and synthetic examples; [CERN-OHL-S-2.0](LICENSE-CERN-OHL-S-2.0.txt) for the proposed wiring.
