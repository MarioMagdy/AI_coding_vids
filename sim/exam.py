"""Final exam: a trained brain on new five-lane streets, filmed in full physics. No learning happens here.

python exam.py <out> <brain.pt> <walker.pt> <streets> <seconds> <seed> [first]    prints how each street went; "first" films an untrained brain in the yard instead
"""
import sys, numpy as np, torch
import ppo
from live import LiveCross, Tape, CROWD

if __name__ == "__main__":
    out, brain, walker, streets, seconds, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]); torch.set_num_threads(4); torch.manual_seed(seed)
    first = len(sys.argv) > 7; env = LiveCross(streets, "final", walker, seed=seed); tape = Tape(out); env.tape = tape; env.frames = lambda e: tape.frame()
    if not first: env.tr.reset(np.arange(streets), np.full(streets, 5))
    env.age[:] = -1e9; env.limit = 1e9                                       # same traffic all the way, and nobody is told to hurry
    net = ppo.Net(env.nobs, env.nact); net.load_state_dict(torch.load(brain)); o = env.reset(); tape.start("exam", env, np.arange(env.n), seconds)
    end = np.zeros((streets, 6), int); firsts = np.zeros(env.n, int)
    while tape.on:
        o, _, done, _ = env.step(net.act(o, 0 if not first else 1.0)); 
        for i in np.flatnonzero(done): c = tape.d[-1][1][i] if tape.d else 0; end[env.g[i], c] += 1; firsts[i] = firsts[i] or c
    f = firsts.reshape(streets, CROWD)
    for s in range(streets): print(f"street {s:2d}: hit {end[s, 1]:3d} crossed {end[s, 2]:3d} | first attempt: hit {(f[s] == 1).sum():2d} crossed {(f[s] == 2).sum():2d} still trying {(f[s] == 0).sum():2d}")
    print(f"all: {end[:, 2].sum()} crossed of {end[:, 1:].sum()} finished attempts")
