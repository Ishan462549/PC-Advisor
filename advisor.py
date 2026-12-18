"""Offline rule-based PC advisor. Prices in INR."""
from pathlib import Path
from itertools import product
import math
import re
import pandas as pd

ROOT = Path(__file__).resolve().parent
WEIGHTS = {'gaming': (3, 10, 1, 1), 'editing': (6, 4, 6, 5),
           'study': (2, 0, 2, 2)}
KINDS = 'cpu board memory gpu ssd psu case cooler'.split()


def check(parts):
    cpu, board, memory, gpu, _, psu, _, _ = parts
    if cpu.socket != board.socket or cpu.ram != board.ram or memory.ram != board.ram:
        return 'Socket or memory mismatch'
    if gpu.watts == 0 and cpu.igpu != 'yes':
        return 'CPU needs a graphics card'
    if psu.watts < required_power(parts):
        return 'Power supply too small'
    return None


def required_power(parts):
    load = sum(p.watts for p in parts if p.kind != 'psu')
    return math.ceil(load * 1.30)


def catalogue(path=ROOT / 'parts.csv'):
    df = pd.read_csv(path, keep_default_na=False)
    groups = [list(df[df.kind == kind].itertuples(index=False)) for kind in KINDS]
    options = [parts for parts in product(*groups) if not check(parts)]
    if not options:
        raise ValueError('No compatible builds. Check parts.csv.')
    return options


def cost(parts):
    return sum(p.price for p in parts)


def score(parts, purpose):
    values = [parts[i].points for i in (0, 3, 2, 4)]
    # Study tasks have diminishing returns. Avoid unnecessary upgrades.
    if purpose == 'study':
        values = [min(v, limit) for v, limit in zip(values, (6, 1, 3, 4))]
    return sum(v*w for v, w in zip(values, WEIGHTS[purpose]))


def recommend(options, purpose, budget):
    feasible = (p for p in options if cost(p) <= budget)
    return max(feasible, key=lambda p: (score(p, purpose), -cost(p)), default=None)


def parse(message):
    text = message.lower().replace(',', '')
    purpose = next((p for p, pattern in {
        'editing': r'edit|video|render', 'gaming': r'gam|play', 'study': r'stud|office|school'
    }.items() if re.search(pattern, text)), None)
    match = re.search(r'(?<!\w)(\d+(?:\.\d+)?)\s*(k|lakhs?|l)?\b', text)
    budget = None
    if match:
        unit = match[2]
        value = float(match[1]) * (1000 if unit == 'k' else 100000 if unit else 1)
        if math.isfinite(value) and value >= 1:
            budget = round(value)
    return purpose, budget


def main():
    options = catalogue()
    purpose = budget = None
    print('PRE-BUILDER | Offline estimates in INR • Tower only')
    print('Try "gaming under 65k", "editing 1 lakh" or "study 40000".')
    print('Change either preference, or type save, reset or quit.')
    while True:
        try:
            msg = input('You > ').strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if msg in ('quit', 'exit', 'q'):
            break
        if msg == 'reset':
            purpose = budget = None
            print('Preferences cleared.')
            continue
        new_use, new_limit = parse(msg)
        if not new_use and not new_limit and msg != 'save':
            print('Enter gaming, editing or study and a positive INR budget.')
            continue
        purpose, budget = new_use or purpose, new_limit or budget
        if not purpose or not budget:
            print('What is your INR budget?' if purpose else 'Gaming, editing or study?')
            continue
        parts = recommend(options, purpose, budget)
        if not parts:
            print(f'No fit. Minimum compatible tower: INR {min(map(cost, options)):,}.')
            continue
        if msg == 'save':
            path = ROOT / 'build.csv'
            pd.DataFrame(parts)[['kind','name','price']].to_csv(path, index=False)
            print('Saved', path)
            continue
        print(f'\n{purpose.upper()}  /  INR {budget:,} limit')
        for part in parts:
            print(f'{part.kind:8} {part.name:34} {part.price:>8,}')
        print(f'Total INR {cost(parts):,} | Remaining INR {budget-cost(parts):,}')
        print(f'{parts[0].socket} • {parts[2].ram} • PSU {parts[5].watts} W / '
              f'{required_power(parts)} W estimated minimum including 30% margin')
        print({'gaming':'Prioritised graphics performance.',
               'editing':'Weighted CPU, memory and storage heavily.',
               'study':'Capped upgrades for everyday study tasks.'}[purpose])
        print('Illustrative prices. Verify exact parts, BIOS, connectors and clearances.\n')


if __name__ == '__main__':
    main()
