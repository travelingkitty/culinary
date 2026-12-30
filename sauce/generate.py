"""Generates the Periodic Table of Sauce: every allowed liquid x structure x accent, with quantities.

Run from the repository root:  python sauce/generate.py
"""
import json, os, re, shutil, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))

# symbol, name, traits, allergens
#   acid: sour enough to season an emulsion     weak: must be concentrated when only a little is used
#   strong: bitter, sour or boozy, so it is cut half and half when it is the bulk of the sauce
BASES = {
    'Ck': ('Chicken stock', 'weak', ''), 'Mu': ('Mushroom broth', 'weak', ''), 'Da': ('Dashi', 'weak', 'fish'),
    'Mi': ('Milk', 'dairy', 'milk'), 'Cr': ('Cream', 'dairy', 'milk'), 'Co': ('Coconut milk', '', 'coconut'),
    'Rw': ('Red wine', 'acid weak strong wine', 'sulfites'), 'Ww': ('White wine', 'acid weak strong wine', 'sulfites'),
    'Be': ('Beer', 'weak strong alcohol', 'gluten'), 'Ci': ('Dry cider', 'acid weak strong alcohol', 'sulfites'),
    'To': ('Tomato juice', 'acid', ''), 'Or': ('Orange juice', 'acid strong', ''), 'Le': ('Lemon juice', 'acid strong', ''),
    'Cf': ('Coffee', 'strong', ''), 'Te': ('Black tea', 'strong', ''),
}
MECHS = {
    'reduction': ('Reduction', 'Boil the water away until what is left has body.'),
    'roux': ('Roux', 'Swell starch until it traps the liquid.'),
    'mayo': ('Cold emulsion', 'Beat oil into droplets too small to escape.'),
    'holl': ('Warm emulsion', 'Beat in warm butter while the egg yolk sets just enough to hold it.'),
    'blanc': ('Butter emulsion', 'Whisk in cold butter so it softens but never separates.'),
    'vin': ('Loose emulsion', 'Shake oil and liquid together and serve before they notice.'),
    'paste': ('Seed paste', 'Let ground sesame drink the liquid and seize it.'),
    'custard': ('Custard', 'Warm egg yolks until they thicken, and stop.'),
    'puree': ('Puree', 'Crowd the liquid with vegetable.'),
}
BITTER = 'boiling it down concentrates the bitterness'
FORBIDDEN = {
    ('reduction', 'Mi'): 'milk scorches and splits before it thickens', ('reduction', 'Le'): 'reduced lemon juice is a dare',
    ('reduction', 'Cf'): BITTER, ('reduction', 'Te'): BITTER, ('reduction', 'Be'): BITTER,
    ('roux', 'Le'): 'half a litre of thickened lemon juice helps nobody',
    ('mayo', 'Mi'): 'it adds water and almost no flavor', ('mayo', 'Cr'): 'it adds water and almost no flavor',
    ('holl', 'Mi'): 'it adds water and almost no flavor', ('holl', 'Cr'): 'it adds water and almost no flavor',
    ('blanc', 'Mi'): 'milk scorches when reduced this far', ('blanc', 'Cr'): 'it collapses into the cream reduction, which is already in the table',
    ('blanc', 'Le'): 'reduced lemon juice is a dare', ('blanc', 'Cf'): BITTER, ('blanc', 'Te'): BITTER, ('blanc', 'Be'): BITTER,
    ('vin', 'Mi'): 'the vinegar curdles it',
    ('paste', 'Cr'): 'fat on fat, with nothing left to seize',
    **{('paste', b): 'nothing cooks off the raw alcohol' for b in ('Rw', 'Ww', 'Be', 'Ci')},
    **{('custard', b): 'this much acid curdles the custard' for b in ('Rw', 'Ww', 'Ci', 'To', 'Or', 'Le')},
    ('puree', 'Le'): 'sour baby food', **{('puree', b): 'nothing cooks off the raw alcohol' for b in ('Rw', 'Ww', 'Be', 'Ci')},
}
KNOWN = {
    ('roux', 'Mi'): 'Béchamel', ('roux', 'Ck'): 'Velouté', ('roux', 'To'): 'Sauce tomate, the old French way',
    ('mayo', 'Le'): 'Mayonnaise', ('holl', 'Le'): 'Hollandaise', ('holl', 'Or'): 'Maltaise', ('holl', 'Ww'): 'Béarnaise, near enough',
    ('blanc', 'Ww'): 'Beurre blanc', ('blanc', 'Rw'): 'Beurre rouge',
    ('reduction', 'Rw'): 'Red wine pan sauce', ('reduction', 'Ww'): 'White wine pan sauce', ('reduction', 'Ck'): 'Jus', ('reduction', 'Cr'): 'Cream sauce',
    ('vin', 'Le'): 'Ladolemono', ('vin', 'Or'): 'Citrus vinaigrette', ('vin', 'To'): 'Tomato vinaigrette',
    ('paste', 'Le'): 'Tarator (tahini sauce)', ('custard', 'Mi'): 'Crème anglaise', ('custard', 'Da'): 'Chawanmushi, made pourable',
    ('puree', 'Cf'): 'Coffee Soup',
}
OURS = {('puree', 'Cf')}   # found before the table was, and still only a conjecture
# squares the rules forbid that exist anyway
ANOMALIES = {
    ('custard', 'Le'): ('Lemon curd', 'Sugar and butter protect the yolks from the acid.'),
    ('custard', 'Ww'): ('Zabaglione', 'Sugar and constant whisking hold the yolks together.'),
    ('reduction', 'Mi'): ('Dulce de leche', 'Plenty of sugar, patience and often a pinch of baking soda stop it splitting.'),
}
# accent: ingredient line, when it goes in, allergens
ACCENTS = {
    'black pepper': ('1 tsp coarsely ground black pepper', 'end', ''), 'ginger': ('2 tsp finely grated fresh ginger', 'end', ''),
    'smoked paprika': ('1 tsp smoked paprika', 'end', ''), 'mustard': ('2 tsp Dijon mustard', 'end', 'mustard'),
    'tarragon': ('1 tbsp chopped fresh tarragon', 'end', ''), 'cardamom': ('1/4 tsp ground cardamom', 'end', ''),
    'miso': ('2 tsp white miso, loosened with a spoonful of the sauce', 'end', 'soy'), 'toasted sesame': ('2 tsp toasted sesame seeds, lightly crushed', 'end', 'sesame'),
}
CLASH = {('tarragon', b) for b in ('Cf', 'Te', 'Co', 'Da')} | {('cardamom', b) for b in ('Da', 'To', 'Mu')} | {('mustard', b) for b in ('Cf', 'Te', 'Da')} | {('smoked paprika', 'Te')}
MCLASH = {('toasted sesame', 'paste'), ('mustard', 'custard')}
START = {'black pepper'}

def recipe(m, b):
    """ingredients, steps, allergens, yield in ml, serving idea"""
    name, tr, al = BASES[b]; n = name.lower(); t = tr.split(); A = set(filter(None, [al]))
    acid, strong, weak = 'acid' in t, 'strong' in t, 'weak' in t; un = 'unsalted ' if b in ('Ck', 'Mu', 'Da') else ''
    if b in ('Cf', 'Te'): n = {'Cf': 'strong brewed coffee', 'Te': 'strong brewed black tea'}[b]
    def small(ml):
        """a small amount of flavorful liquid; thin liquids are concentrated first"""
        if weak: return f'{ml*5} ml {un}{n}', f'Simmer the {n} until about {ml} ml is left. Let it cool until just warm.'
        return f'{ml} ml {un}{n}', None
    def bulk(ml, cut):
        if strong: return [f'{ml//2} ml {n}', f'{ml//2} ml {cut}']
        return [f'{ml} ml {un}{n}']
    sour = [] if acid else ['1 tsp lemon juice']
    if m == 'reduction':
        if b in ('Cr', 'Co'):
            return [f'500 ml {n}'], [f'Simmer the {n} gently in a wide pan, stirring often, until about 300 ml is left and it coats a spoon.'], A, 300, 'pasta or roast chicken'
        return [f'500 ml {un}{n}', '1 shallot, finely chopped', '40 g cold butter, cubed'], [f'Boil the {n} with the shallot in a wide pan until about 125 ml is left.', 'Take it off the heat and whisk in the butter a few cubes at a time.'], A | {'milk'}, 160, 'steak, chops or roast mushrooms'
    if m == 'roux':
        liq = bulk(500, 'unsalted chicken or vegetable stock')
        return liq+['30 g butter', '30 g plain flour'], ['Warm the liquid in one pan. In another, melt the butter, stir in the flour and cook for 2 minutes.', 'Whisk in the warm liquid a ladle at a time, until smooth.', 'Simmer for at least 5 minutes, stirring, until it coats a spoon and no longer tastes of flour.'], A | {'milk', 'gluten'}, 500, 'anything baked, braised or poured over'
    if m == 'mayo':
        q, s = small(20)
        return [q, '1 pasteurized egg yolk', '180 ml neutral oil']+(['2 tsp lemon juice'] if not acid else []), ([s] if s else [])+[f'Whisk the yolk with the {n}'+('' if acid else ' and lemon juice')+' and a pinch of salt.', 'Whisk in the oil, drop by drop at first and then in a thin stream, until thick.'], A | {'egg'}, 210, 'sandwiches, fries and cold leftovers'
    if m == 'holl':
        q, s = small(30)
        return [q, '3 egg yolks', '180 g butter, melted and warm']+sour, ([s] if s else [])+[f'Whisk the yolks with the {n} in a bowl over barely simmering water until thick and pale, at about 70 C (160 F).', 'Take the bowl off the heat and whisk in the butter in a thin stream.']+([] if acid else ['Sharpen it with the lemon juice.']), A | {'egg', 'milk'}, 250, 'eggs, asparagus or steak'
    if m == 'blanc':
        return [f'150 ml {un}{n}', '1 shallot, finely chopped', '170 g cold butter, cubed']+(['2 tsp white wine vinegar'] if not acid else []), [f'Simmer the {n}'+('' if acid else ', vinegar')+' and shallot until about 30 ml is left.', 'Turn the heat to its lowest and whisk in the butter a cube at a time. It should look creamy, never oily. Do not let it boil.', 'Strain out the shallot.'], A | {'milk'}, 190, 'fish, scallops or leeks'
    if m == 'vin':
        q, s = small(40)
        v = [] if b in ('Le', 'Or', 'To') else ['20 ml sherry vinegar']
        return [q]+v+['120 ml olive oil', '1/2 tsp honey'], ([s] if s else [])+['Put everything in a jar with a pinch of salt, close the lid and shake hard for 20 seconds.', 'Dress and serve before it separates. If it does, shake it again.'], A, 180, 'salad, warm potatoes or grilled vegetables'
    if m == 'paste':
        thin = b == 'Le'
        return (['50 ml lemon juice', '80 ml cold water'] if thin else [f'120 ml {un}{n}, cooled']+([] if acid else ['1 tbsp lemon juice']))+['120 g tahini'], ['Whisk the liquid into the tahini a spoonful at a time. It will seize and look ruined. Keep going.', 'Stop when it is pale, smooth and pourable.'], A | {'sesame'}, 230, 'roast vegetables, noodles or falafel'
    if m == 'custard':
        liq = bulk(500, 'cream')
        if strong: A = A | {'milk'}
        extra = ' For dessert, whisk 60 g sugar into the yolks.' if b in ('Mi', 'Cr', 'Co', 'Cf', 'Te') else ''
        return liq+['5 egg yolks'], ['Heat the liquid until steaming, not boiling.', 'Whisk it slowly into the yolks, then return everything to the pan.'+extra, 'Stir constantly over low heat until it coats a spoon, at about 80 C (176 F). Strain at once. Above 85 C (185 F) it scrambles.'], A | {'egg'}, 560, 'fruit and cake' if extra else 'steamed vegetables or rice'
    if m == 'puree':
        if b == 'Cf': return ['300 g sweet potato', '100 ml broth-brewed coffee', '200 ml coconut milk', '1 tbsp white miso', '1 tbsp tahini'], ['See [Theorem 1](../../../recipes/001-coffee-soup.md) for the full method.', 'Roast the sweet potato at 200 C (400 F) for 40 to 50 minutes and scoop out the flesh.', 'Blend with everything else until smooth, with the lid vented and covered with a towel.'], {'coconut', 'soy', 'sesame'}, 600, 'a quiet room'
        return ['300 g carrot, squash or sweet potato']+bulk(200, 'unsalted vegetable stock')+['1 tbsp olive oil']+([] if acid else ['1 tsp lemon juice']), ['Roast the vegetable in the oil at 200 C (400 F) until completely soft and browned at the edges, 35 to 50 minutes.', 'Warm the liquid, then blend everything until smooth, with the lid vented and covered with a towel. Add a splash more liquid if needed.'], A, 450, 'grains, fish or a spoon'

def slug(s): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')
SHORT = {'reduction': 'Reduction', 'roux': 'Roux sauce', 'mayo': 'Mayonnaise', 'holl': 'Hollandaise', 'blanc': 'Beurre blanc', 'vin': 'Vinaigrette', 'paste': 'Tahini', 'custard': 'Custard', 'puree': 'Puree'}

def build():
    fams = []; num = 0
    for m in MECHS:
        for b in BASES:
            if (m, b) in FORBIDDEN: continue
            ing, steps, al, ml, use = recipe(m, b); ms = []
            for a in ACCENTS:
                if (a, b) in CLASH or (a, m) in MCLASH or (a == 'miso' and (m, b) in OURS): continue   # Coffee Soup already has miso
                num += 1; ms.append({'id': f'S{num:04d}', 'accent': a})
            fams.append({'id': f'F{len(fams)+1:03d}', 'm': m, 'b': b, 'name': KNOWN.get((m, b)) or f'{BASES[b][0]} {SHORT[m].lower()}', 'known': (m, b) in KNOWN and (m, b) not in OURS,
                         'ing': ing, 'steps': steps, 'al': sorted(al), 'ml': ml, 'use': use, 'ms': ms})
    return fams, num

def manuscript(f, s):
    a = s['accent']; line, _, al = ACCENTS[a]; als = sorted(set(f['al']) | set(filter(None, [al]))); boozy = f['b'] in ('Rw', 'Ww', 'Be', 'Ci')
    how = {'miso': 'Off the heat, stir in the miso, then taste before adding any salt.', 'toasted sesame': 'Scatter with the crushed sesame.'}.get(a, f'Stir in the {a} and season with salt to taste.')
    head = f"# {s['id']}: {f['name']} with {a}\n\n**Family:** {f['id']}, {BASES[f['b']][0].lower()} x {MECHS[f['m']][0].lower()} · **Status:** {'Known sauce, accented' if f['known'] else 'Predicted'} · **Tastings:** 0 · **Makes:** about {f['ml']} ml\n"
    out = head+'\n## Ingredients\n\n'+''.join(f'- {i}\n' for i in f['ing']+[line, 'Salt'])+'\n## Method\n\n'+''.join(f'{i}. {t}\n' for i, t in enumerate(f['steps']+[how+(' Serve straight away.' if f['m'] in ('holl', 'blanc') else '')], 1))
    out += f"\n**Try it on:** {f['use']}.\n**Allergens:** {', '.join(als) if als else 'none of the common ones; check your labels'}.\n"
    if boozy: out += '**Alcohol:** cooking removes only part of it.\n'
    return out

if __name__ == '__main__':
    fams, num = build(); root = os.path.join(HERE, 'manuscripts')
    if os.path.isdir(root): shutil.rmtree(root)
    idx = ['# Index of manuscripts\n', f'{num} manuscripts in {len(fams)} families. Generated by [generate.py](generate.py).\n']
    for m, (title, why) in MECHS.items():
        idx.append(f'\n## {title}\n\n{why}\n')
        for f in (x for x in fams if x['m'] == m):
            d = f"{f['id']}-{slug(f['name'])}"; os.makedirs(os.path.join(root, d)); links = []
            for s in f['ms']:
                fn = f"{s['id']}-{slug(s['accent'])}.md"; open(os.path.join(root, d, fn), 'w', encoding='utf-8', newline='\n').write(manuscript(f, s)); links.append(f"[{s['accent']}](manuscripts/{d}/{fn})")
            idx.append(f"- **{f['id']} {f['name']}**{' (known)' if f['known'] else ''}: "+', '.join(links))
    open(os.path.join(HERE, 'INDEX.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(idx)+'\n')
    data = {'bases': {k: v[0] for k, v in BASES.items()}, 'mechs': {k: list(v) for k, v in MECHS.items()}, 'forbidden': {f'{m}|{b}': w for (m, b), w in FORBIDDEN.items()}, 'odd': {f'{m}|{b}': w for (m, b), w in ANOMALIES.items()},
            'fams': fams, 'accents': {k: [v[0], v[2]] for k, v in ACCENTS.items()}, 'n': num}
    page = open(os.path.join(HERE, 'page.template.html'), encoding='utf-8').read().replace('/*DATA*/null', json.dumps(data, separators=(',', ':')).replace('</', '<\\/'))
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
    k = sum(f['known'] for f in fams); print(f'{num} manuscripts, {len(fams)} families, {k} known, {len(fams)-k} predicted, {len(FORBIDDEN)-len(ANOMALIES)} forbidden, {len(ANOMALIES)} anomalies, {len(BASES)*len(MECHS)} squares')
