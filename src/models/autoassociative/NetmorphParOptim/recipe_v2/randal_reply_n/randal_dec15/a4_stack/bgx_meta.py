"""Stored-item metadata for our runners (Randal's request of 2026-12-16; BEC doc/Working-with-stored-data.md). Added 2026-12-29.
Only on stack a4, the default from 2026-12-30: returns nothing when BGX_STACK names another stack (a3_stack/env.sh sets a3), so a3 runs send
exactly the same requests as before. BGX_STACK unset = a4.

Scheme (a4_stack/REPORT.md):
  batch      = experiment id, e.g. 'autoassoc-R1'
  sample     = integer: the Netmorph seed of the network (0 when there is none)
  tags       = ['john', 'autoassoc', 'stack-a4', 'compat' | 'newdefaults']   (the last only for Netmorph-grown items)
  parameters = {'network': <name>, ...}
  growth     = from 2026-12-30, when the launcher used growth_order.choose(): parameters.growth_order = 'sequential' | 'concurrent',
               and tag 'nondeterministic' for concurrent growth (growth_order.py; R1A4: concurrent growths do not repeat)

Use: sim.Netmorph_Start(txt, _NeuronClass='LIFC', **BM.kw('autoassoc-R1', seed, 'Hp1', recipe_text=txt))
     sim.ModelSave(name, **BM.kw('autoassoc-R1', seed, 'Hp1', rules=BM.rules(txt)))"""
import os

BASE_TAGS = ['john', 'autoassoc', 'stack-a4']


def on():
    return os.environ.get('BGX_STACK', 'a4') == 'a4'


def rules(recipe_text):
    """'compat' if the recipe asks for the Netmorph rules of 2026.11, else 'newdefaults'."""
    return 'compat' if 'netmorph_compat=2026.11' in (recipe_text or '') else 'newdefaults'


def info(batch, sample, network, recipe_text=None, rules_=None, parameters=None):
    if not on():
        return None
    r = rules_ if rules_ is not None else (rules(recipe_text) if recipe_text is not None else None)
    m = dict(batch=str(batch), sample=int(sample), tags=BASE_TAGS + ([r] if r else []),
             parameters=dict(network=str(network), **(parameters or {})))
    go = os.environ.get('BGX_GROWTH_ORDER')     # set by growth_order.choose() only, so scripts that do not use it send the same metadata as before
    if go:
        m['parameters'].setdefault('growth_order', go)
        if go == 'concurrent':
            m['tags'].append('nondeterministic')
    return m


def kw(batch, sample, network, recipe_text=None, rules=None, parameters=None):
    """Keyword arguments for Netmorph_Start / Netmorph_RunAndWait / ModelSave: {'metadata': {...}} on a4, {} otherwise."""
    m = info(batch, sample, network, recipe_text, rules, parameters)
    return {'metadata': m} if m else {}
