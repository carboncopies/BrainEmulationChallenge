"""ND (PREREG_ND.md): build the Netmorph text for one new-defaults growth from the H recipe of the same seed.
Changes to combo_h/grow/H<n>/design/sheets/effective/s0000.netmorph (the text R1 sent, minus R1's D_IP edit), and nothing else:
  1. remove 'neurite_diameter_model=rall;'  -> Netmorph default path_distance, and with it avoid_fibres (default on);
     no netmorph_compat line -> synapse_distance=surface (default) and the other 2026-12 defaults;
  2. In and In_int: disc -> hexagon, final radius override 200 -> 220 (center to corner; same area as the disc of r 200);
  3. Randal's patch (BEC 0d675abf): attraction_wraparound=In; attraction_half_distance=3 on every axon attraction chain (axondm);
  4. D_synmax (surface gaps) set explicitly at the end: PP <pp>, PI 0.2, IP <ip>, II 0.2 (the final PP/IP override lines are replaced).
Usage: python nd_recipe.py <seed> <ip> <pp> [out]   (prints the diff summary)"""
import sys, os
RN = os.path.abspath(__file__).split('/randal_reply_n/')[0] + '/randal_reply_n'
SRC = {63121: 'H1', 63122: 'H2', 63123: 'H3'}


def fmt(x):
    return ('%g' % x)


def build(seed, ip, pp):
    src = os.path.join(RN, 'combo_h/grow/%s/design/sheets/effective/s0000.netmorph' % SRC[seed]); t = open(src).read()
    def sub1(old, new):
        nonlocal t
        assert t.count(old) == 1, (old, t.count(old)); t = t.replace(old, new)
    assert ('randomseed=%d;' % seed) in t and 'netmorph_compat' not in t
    sub1('neurite_diameter_model=rall;\n', '# ND: rall removed -> path_distance (Netmorph default since 2026-12), with avoid_fibres.\n')
    sub1('In.shape=disc;\nIn.neurons=0;\nIn.pyramidal=96;', 'In.shape=hexagon;\nIn.neurons=0;\nIn.pyramidal=96;')
    sub1('In_int.shape=disc;', 'In_int.shape=hexagon;')
    # final overrides (the lines after the effective sheet; later lines win in Netmorph)
    tail_at = t.rindex('In.pyramidal=128;'); head, tail = t[:tail_at], t[tail_at:]
    for old, new in (('In.shape.radius=200;', 'In.shape.radius=220;'), ('In_int.shape.radius=200;', 'In_int.shape.radius=220;'),
                     ('D_synmax.pyramidal.pyramidal=0.017;\n', ''), ('D_synmax.interneuron.pyramidal=0.15;\n', '')):
        assert tail.count(old) == 1, old; tail = tail.replace(old, new)
    t = head + tail
    assert t.count('\nall_axons.axondm.direction_model=cell_attraction;') == 1 and 'all_interneuron_axons.dm_label=axondm;' in t
    t = t.rstrip('\n') + '\n' + '\n'.join([
        '# ND (PREREG_ND.md): Randal\'s hexagonal patch with wrap-around attraction (BEC 0d675abf), and surface D_synmax.',
        'attraction_wraparound=In;',
        'all_axons.axondm.attraction_half_distance=3;',
        'all_interneuron_axons.axondm.attraction_half_distance=3;',
        'D_synmax.pyramidal.pyramidal=%s;' % fmt(pp),
        'D_synmax.pyramidal.interneuron=0.2;',
        'D_synmax.interneuron.pyramidal=%s;' % fmt(ip),
        'D_synmax.interneuron.interneuron=0.2;', '']) 
    return t, src


if __name__ == '__main__':
    seed, ip, pp = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]); t, src = build(seed, ip, pp)
    if len(sys.argv) > 4: open(sys.argv[4], 'w').write(t)
    import difflib; print(''.join(difflib.unified_diff(open(src).read().splitlines(1), t.splitlines(1), 'H', 'ND', n=0)))
