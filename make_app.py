"""Export the Python recommender's optimal builds at every price breakpoint."""
import json
from advisor import catalogue, score, cost, required_power, WEIGHTS, ROOT


def export(options):
    result = {}
    for use in WEIGHTS:
        # Preserve the original catalogue order for ties in score and price.
        ordered = sorted(options, key=lambda p: (cost(p), -score(p, use)))
        best = -1
        builds = []
        for parts in ordered:
            rating = score(parts, use)
            if rating <= best:
                continue
            best = rating
            builds.append(dict(total=cost(parts), watts=required_power(parts),
                               socket=parts[0].socket, ram=parts[2].ram, psu=parts[5].watts,
                               parts=[[p.kind, p.name, p.price] for p in parts]))
        result[use] = builds
    return result


if __name__ == '__main__':
    data = json.dumps(export(catalogue())).replace('<',r'\u003c')
    template = (ROOT/'interface.template').read_text(encoding='utf8')
    (ROOT/'index.html').write_text(template.replace('__BUILDS__',data),encoding='utf8')
