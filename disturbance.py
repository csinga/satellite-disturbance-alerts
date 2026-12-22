"""Screening satellite scenes for disturbance."""

from collections import deque


def ratio(a, b):
    return (a-b)/(a+b) if a+b else None


def classify(pixel):
    if len(pixel) != 3:
        raise ValueError("Need baseline, event and follow-up")
    if any(obs is None for obs in pixel):
        return "unknown"
    values = []
    for blue, red, nir, swir in pixel:
        if not all(0 <= x <= 1 for x in (blue,red,nir,swir)):
            raise ValueError("Invalid reflectance")
        values.append((ratio(nir,red),ratio(nir,swir),ratio(swir+red,nir+blue)))
    if any(None in v for v in values):
        return "unknown"
    before, event, after = values
    if before[0]-event[0] < .25:
        return "stable"
    if before[0]-after[0] < .15:
        return "recovery"
    if before[1]-event[1] >= .65:
        return "burn candidate"
    return "exposed ground" if after[2] > 0 else "canopy decline"


def analyze(data):
    grid = data["grid"]
    width = data["cell_m"]
    if not grid or not grid[0] or not 0 < width < 100000 or any(len(r)!=len(grid[0]) for r in grid):
        raise ValueError("Expected rectangular metric grid")
    labels = [[classify(data["series"][key]) for key in row] for row in grid]
    pending = {(y,x) for y,row in enumerate(labels) for x,v in enumerate(row)
               if v not in ("stable","unknown","recovery")}
    patches = []
    while pending:
        start = min(pending)
        pending.remove(start)
        label = labels[start[0]][start[1]]
        q, cells = deque([start]), []
        while q:
            y,x = q.popleft()
            cells.append([y,x])
            for a,b in ((y,x-1),(y,x+1),(y-1,x),(y+1,x)):
                if (a,b) in pending and labels[a][b] == label:
                    q.append((a,b))
                    pending.remove((a,b))
        patches.append(dict(flag=label, cells=cells, area_ha=len(cells)*width**2/10000))
    return dict(labels=labels, patches=sorted(patches,key=lambda p:-p["area_ha"]))

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
