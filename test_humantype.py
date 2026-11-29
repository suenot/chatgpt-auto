import random, statistics
import humantype as h

PHRASES = ["да, круто, мне нравится, продолжай", "давай делай дальше", "отлично, двигайся дальше", "хорошо, продолжай в том же духе"]

def sim(n=4000, seed=1):
    rng = random.Random(seed)
    cpms, typo_events, chars = [], 0, 0
    for k in range(n):
        t = PHRASES[k % len(PHRASES)]
        acts = h.plan(t, rng)
        assert h.apply(acts) == t, (t, h.apply(acts))
        cpms.append(len(t) / (h.duration_ms(acts) / 60000))
        chars += len(t)
    return cpms

def typo_rate(n=4000, seed=2):
    rng = random.Random(seed); events = chars = 0
    for k in range(n):
        t = PHRASES[k % len(PHRASES)]
        acts = h.plan(t, rng)
        # one typo event = one run of backspaces
        prev = False
        for a in acts:
            is_b = a.kind == "backspace"
            if is_b and not prev: events += 1
            prev = is_b
        chars += len(t)
    return events / chars

if __name__ == "__main__":
    c = sim()
    # overall rate = total chars / total time, not the mean of per-message rates
    rng = random.Random(3); tot_c = tot_ms = 0
    for k in range(4000):
        t = PHRASES[k % len(PHRASES)]; a = h.plan(t, rng); tot_c += len(t); tot_ms += h.duration_ms(a) - a[0].wait_ms
    print("mean cpm per message: %.0f (median %.0f)" % (statistics.mean(c), statistics.median(c)))
    print("overall cpm excl. start pause: %.0f" % (tot_c / (tot_ms / 60000)))
    print("typo events per char: %.3f" % typo_rate())
