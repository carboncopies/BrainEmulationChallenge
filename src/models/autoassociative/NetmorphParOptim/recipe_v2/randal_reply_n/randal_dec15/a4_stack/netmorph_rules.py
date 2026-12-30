"""Which Netmorph rules our autoassoc recipes grow with on stack a4 (default from 2026-12-30). See a4_stack/REPORT.md.

  compat       (DEFAULT) add `netmorph_compat=2026.11;`: the rules of Netmorph 2026.11 (center-line synapse distance, no fibre
               avoidance, no default diameter model). On a4 this grows the same network as a3 (smoke: 380/380 pairs identical).
  newdefaults  (EXPLICIT) Netmorph 2026.12 rules: no compat line, and `neurite_diameter_model=rall;` removed so that the default
               path_distance diameters and avoid_fibres apply (smoke variant c). Keeping rall without compat (smoke variant b:
               rall fibres up to 10 um under the surface rule, +60% contacts, no avoidance) is never done here.
  asis         the recipe text unchanged (for recipes that already set their own rules, e.g. Randal's new autoassociative recipe).

Choose with the argument, or the environment variable BGX_NETMORPH_RULES (a4_stack/env.sh sets compat). With BGX_STACK set to
another stack (a3_stack/env.sh) and neither given: asis, so a3 runs grow exactly the text they did before.
Use:  txt, rules = NR.apply(txt)          # -> (text to grow, rules actually used)"""
import os, re

COMPAT_LINE = 'netmorph_compat=2026.11;'
CHOICES = ('compat', 'newdefaults', 'asis')
_COMPAT_RE = re.compile(r'^\s*netmorph_compat\s*=\s*([^;]*);', re.M)
_RALL_RE = re.compile(r'^\s*neurite_diameter_model\s*=\s*rall\s*;[^\n]*\n?', re.M)


def chosen(rules=None):
    if not rules and not os.environ.get('BGX_NETMORPH_RULES') and os.environ.get('BGX_STACK', 'a4') != 'a4':
        return 'asis'      # another stack chosen on purpose (a3_stack/env.sh): recipe text exactly as before
    r = rules or os.environ.get('BGX_NETMORPH_RULES') or 'compat'
    if r not in CHOICES:
        raise ValueError('BGX_NETMORPH_RULES/rules must be one of %s, not %r' % (CHOICES, r))
    return r


def apply(txt, rules=None):
    r = chosen(rules)
    if r == 'asis':
        return txt, ('compat' if _COMPAT_RE.search(txt) else 'newdefaults')
    found = _COMPAT_RE.findall(txt)
    if r == 'compat':
        if found:
            if any(v.strip() != '2026.11' for v in found):
                raise ValueError('recipe sets netmorph_compat=%s; expected 2026.11' % found)
            return txt, 'compat'
        sep = '' if txt.endswith('\n') else '\n'
        return txt + sep + '\n# Netmorph rules of 2026.11 (a4_stack/netmorph_rules.py, compat: the default for continuity from 2026-12-30).\n' + COMPAT_LINE + '\n', 'compat'
    # newdefaults
    if found:
        raise ValueError('newdefaults asked for, but the recipe itself sets netmorph_compat=%s' % found)
    return _RALL_RE.sub('# neurite_diameter_model=rall removed (a4_stack/netmorph_rules.py, newdefaults: Netmorph default path_distance).\n', txt), 'newdefaults'


if __name__ == '__main__':      # self-check on the a3 smoke recipe
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'a3_stack', 'smoke', 'nesvbp-xor-res-sep-targets')).read()
    c, rc = apply(t, 'compat'); n, rn = apply(t, 'newdefaults'); a, ra = apply(t, 'asis')
    assert rc == 'compat' and c.count(COMPAT_LINE) == 1 and apply(c, 'compat')[0] == c
    assert rn == 'newdefaults' and 'neurite_diameter_model=rall;' not in n.replace('# neurite_diameter_model=rall removed', '') and COMPAT_LINE not in n
    assert a == t and ra == 'newdefaults'
    try:
        apply(c, 'newdefaults'); raise SystemExit('newdefaults on a compat recipe must fail')
    except ValueError:
        pass
    print('ok', len(t), len(c), len(n))
