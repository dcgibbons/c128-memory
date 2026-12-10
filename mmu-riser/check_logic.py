#!/usr/bin/env python3
"""Check the discrete 74AHCT/ACT MMU-riser netlist against all 512 input states.

Reads the actual pin-to-net connections from design.get_design() for U3/U4
(74ACT153), U5 (74AHCT125), and U6 (74AHCT04), evaluates the circuit for every
combination of (A0, A1, A2, A3, RW, D0, D1, D6, D7), and verifies exact
agreement with gal/check_gal.intended().
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "common"), os.path.join(HERE, "gal")]

import check_gal  # noqa: E402
import design as D  # noqa: E402


def _val(net, env):
    if net == "GND":
        return 0
    if net == "+5V":
        return 1
    return env[net]


def _eval_7404(part, env):
    for a_pin, y_pin in ((1, 2), (3, 4), (5, 6), (9, 8), (11, 10), (13, 12)):
        ynet = part.pins.get(str(y_pin))
        if ynet:
            env[ynet] = 1 - _val(part.pins[str(a_pin)], env)


def _eval_74153(part, env):
    s1 = _val(part.pins["2"], env)
    s0 = _val(part.pins["14"], env)
    sel = (s1 << 1) | s0
    # Half 1: /1G=1, 1C0..1C3=6,5,4,3 -> 1Y=7
    # Half 2: /2G=15, 2C0..2C3=10,11,12,13 -> 2Y=9
    halves = [
        ("1", ["6", "5", "4", "3"], "7"),
        ("15", ["10", "11", "12", "13"], "9"),
    ]
    for g_pin, c_pins, y_pin in halves:
        ynet = part.pins.get(y_pin)
        if ynet:
            if _val(part.pins[g_pin], env):
                env[ynet] = 0
            else:
                env[ynet] = _val(part.pins[c_pins[sel]], env)


def _eval_74125(part, env):
    out = {}
    for oe_pin, a_pin, y_pin in ((1, 2, 3), (4, 5, 6), (10, 9, 8), (13, 12, 11)):
        ynet = part.pins.get(str(y_pin))
        if ynet:
            out[ynet] = None if _val(part.pins[str(oe_pin)], env) else _val(part.pins[str(a_pin)], env)
    return out


def check():
    parts, _ = D.get_design()
    pm = {p.ref: p for p in parts}
    u3, u4, u5, u6 = pm["U3"], pm["U4"], pm["U5"], pm["U6"]
    names = ["A0", "A1", "A2", "A3", "RW", "D0", "D1", "D6", "D7"]
    bad = []
    for v in range(1 << len(names)):
        inp = {n: (v >> i) & 1 for i, n in enumerate(names)}
        env = dict(inp)
        _eval_7404(u6, env)
        _eval_74153(u3, env)
        _eval_74153(u4, env)
        got = _eval_74125(u5, env)
        want = check_gal.intended(inp)
        if got != want:
            bad.append((inp, got, want))
    return bad


if __name__ == "__main__":
    bad = check()
    for inp, got, want in bad[:10]:
        print("MISMATCH", inp, "got", got, "want", want)
    print("Discrete logic check: %s (512 input combinations)" % ("OK" if not bad else "%d mismatches" % len(bad)))
    sys.exit(1 if bad else 0)
