"""
Step 9e - the capacity scaler: more payments workers when orders wait, fewer when it is quiet (tab 8).

  watch    kafka_consumer_lag per partition of the group "payments", every 2 seconds
  notice   the lag grew 5 samples in a row (10 s) -> add one worker
           no lag for 10 samples (20 s) and more than 1 worker -> remove one
  decide   one change at a time, then wait 4 samples to see its effect.
           Never more than 3 workers: the topic has 3 partitions, a 4th worker would get nothing (step 1a)
  act      change the number of workers; when 3 are not enough, ask a person to add partitions

The load is made up. Run:  python step9b_more_agents/09e_capacity_scaler.py
"""
PARTITIONS, PER_WORKER = 3, 2.0           # one worker handles 2 orders a second
GROW, QUIET, WAIT = 5, 10, 4


def run(load_per_sample: list[float]) -> None:
    lag, workers, grew, quiet, wait, before = 0.0, 1, 0, 0, 0, 0.0
    for t, load in enumerate(load_per_sample):
        lag = max(0.0, lag + (load - PER_WORKER * min(workers, PARTITIONS)) * 2)
        line = f"  {t * 2:3} s  load {load:3.1f}/s  workers {workers}  lag {lag:5.0f}"
        if wait:
            wait -= 1
        else:
            grew = grew + 1 if lag > before + 0.5 else 0
            quiet = quiet + 1 if lag < 1 else 0
            if grew >= GROW and workers < PARTITIONS:
                workers, grew, wait = workers + 1, 0, WAIT
                line += f"   <- lag grew 10 s in a row: +1 worker -> {workers}"
            elif grew >= GROW:
                grew, wait = 0, WAIT
                line += "   <- still growing with 3 workers: ASK A PERSON to add partitions"
            elif quiet >= QUIET and workers > 1:
                workers, quiet, wait = workers - 1, 0, WAIT
                line += f"   <- no lag for 20 s: -1 worker -> {workers}"
        before = lag
        if t % 3 == 0 or "<-" in line:
            print(line)


print("A normal day, then rush hour (5x the orders), then night:")
run([1.2] * 6 + [5.0] * 24 + [0.4] * 40)
print("\nA rush that 3 workers cannot carry (8 orders a second):")
run([8.0] * 24)
