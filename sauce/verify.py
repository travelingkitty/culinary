"""Checks every published manuscript by reading the files, not the generator.

A computer can check that a recipe is complete, in proportion and safe to follow. It cannot check that it is nice.
Run from the repository root:  python sauce/verify.py
"""
import glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); bad = []; seen = {}; checks = 0
NEEDS = {'egg': r'egg yolk', 'milk': r'\bmilk\b(?<!coconut milk)|cream|butter', 'gluten': r'flour|beer', 'sesame': r'tahini|sesame', 'soy': r'miso', 'mustard': r'mustard',
         'fish': r'dashi', 'coconut': r'coconut', 'sulfites': r'\bwine\b(?! vinegar)|cider'}

def amount(text, pattern, unit):
    return sum(float(m.group(1)) for l in text for m in [re.match(rf'- (\d+) {unit} .*', l)] if m and re.search(pattern, l))

files = sorted(glob.glob(os.path.join(HERE, 'manuscripts', '*', '*.md')))
for path in files:
    t = open(path, encoding='utf-8').read(); name = os.path.basename(path)[:5]
    def check(ok, why):
        global checks
        checks += 1
        if not ok: bad.append(f'{name}: {why}')
    ing = re.search(r'## Ingredients\n\n(.*?)\n\n## Method', t, re.S).group(1).split('\n'); method = re.search(r'## Method\n\n(.*?)\n\n', t, re.S).group(1)
    mech = re.search(r' x ([a-z ]+) ·', t).group(1); al = re.search(r'\*\*Allergens:\*\* (.*)\.', t).group(1); body = '\n'.join(ing).lower()
    title = t.split('\n')[0]; check(title.startswith(f'# {name}: '), 'number does not match file'); check(title[8:] not in seen, f'duplicate of {seen.get(title[8:])}'); seen[title[8:]] = name
    check(sum('miso' in l for l in ing) <= 1, 'accent is already in the recipe')
    check('**Tastings:** 0' in t, 'claims a tasting nobody did'); check(len(set(ing)) == len(ing), 'repeated ingredient'); check('Salt' in ing[-1], 'no salt')
    check([int(x) for x in re.findall(r'^(\d+)\. ', method, re.M)] == list(range(1, method.count('\n')+2)), 'steps misnumbered')
    for a, pat in NEEDS.items():
        check(bool(re.search(pat, body)) == (a in al.split(', ')), f'allergen {a} wrong')
    fat = amount(ing, 'butter', 'g'); oil = amount(ing, 'oil', 'ml'); yolk = re.search(r'- (\d+) (?:pasteurized )?egg yolk', body); y = int(yolk.group(1)) if yolk else 0; liq = sum(float(x) for x in re.findall(r'- (\d+) ml (?!olive|neutral)', body))
    if mech == 'cold emulsion': check(120 <= oil/y <= 240, 'oil per yolk'); check('pasteurized' in body, 'raw yolk not pasteurized')
    if mech == 'warm emulsion': check(45 <= fat/y <= 90, 'butter per yolk'); check('70 C' in method, 'no safe yolk temperature')
    if mech == 'roux': check(.04 <= amount(ing, 'flour', 'g')/liq <= .09, 'flour ratio'); check(amount(ing, 'flour', 'g') == fat, 'roux unequal'); check('5 minutes' in method, 'flour undercooked')
    if mech == 'custard': check(80 <= liq/y <= 130, 'liquid per yolk'); check('80 C' in method and '85 C' in method, 'no custard temperatures')
    if mech == 'loose emulsion': check(1.5 <= oil/min(liq, 60) <= 3.2, 'oil to liquid')
    if mech == 'butter emulsion': check(fat >= 150 and 'Do not let it boil' in method, 'butter')
    if mech == 'seed paste': check(.8 <= liq/amount(ing, 'tahini', 'g') <= 1.3, 'liquid to tahini')
    steps = method.split('\n'); check(not any('straight away' in s for s in steps[:-1]), 'served before it is finished')
    if mech in ('warm emulsion', 'butter emulsion'): check('Serve straight away' in steps[-1], 'left to split')
    if re.search(r'blend', method, re.I): check('vented' in method, 'hot blender without a vent')
    if re.search(r'\bwine\b(?! vinegar)|cider|beer', body): check('**Alcohol:**' in t, 'alcohol not flagged')
idx = open(os.path.join(HERE, 'INDEX.md'), encoding='utf-8').read(); links = re.findall(r'\]\((manuscripts/[^)]+)\)', idx)
if len(set(links)) != len(files) or any(not os.path.exists(os.path.join(HERE, l)) for l in links): bad.append('INDEX.md does not match the files')
print(f'{len(files)} manuscripts, {checks} checks, {len(bad)} failures'); print('\n'.join(bad[:40])); sys.exit(bool(bad))
