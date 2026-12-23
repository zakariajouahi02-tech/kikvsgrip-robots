import json, sys, time
import battle as bt
a, b = int(sys.argv[1]), int(sys.argv[2])
out = []
t = time.time()
for sd in range(a, b):
    r = bt.score_seed(sd)
    if r:
        fr, ev, ko = bt.simulate(sd)
        r["win"] = 0 if fr[-1][0][1] >= bt.NWIN else 1
        out.append(r)
json.dump(out, open(f"seeds_{a}_{b}.json", "w"))
print(len(out), "ok in", round(time.time() - t, 1), "s")
