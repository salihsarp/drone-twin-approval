"""Flight pool: many SIH copies in parallel. Workers only fly and return the compact 10 Hz trace (X1); scoring
happens in the main process from stored traces (scoring.py), so a bank build and a later rescore run the same code.
Simulator slots are handed out through a queue."""
from __future__ import annotations
import multiprocessing as mp
import os
from .sim import run_job
from .scoring import pack_grid

_SLOTS = None


def _init(q):
    global _SLOTS
    _SLOTS = q


MAX_TRIES = int(os.environ.get("DT1_FLIGHT_TRIES", "3"))   # a failed flight is flown again, same seed


def _work(item):
    key, job = item
    errs = []
    for attempt in range(MAX_TRIES):
        slot = _SLOTS.get()
        try:
            r = run_job((slot, job))
        except Exception as ex:  # noqa: BLE001 — never let one flight end the whole bank
            errs.append(f"runner error {ex!r}"); continue
        finally:
            _SLOTS.put(slot)
        if not r.ok:
            errs.append(r.error); continue
        t_end = (job.history[-1][0] if job.history else 0.0) + job.horizon_s
        g = r.grid
        if g is None or len(g["t"]) == 0 or g["t"][-1] < t_end - 2.0:   # truncated log: a failed flight
            last = g["t"][-1] if g is not None and len(g["t"]) else 0.0
            errs.append(f"incomplete flight log (to {last:.1f} s of {t_end:.1f} s)"); continue
        note = f"ok after retry: {' | '.join(errs)}" if errs else ""
        return key, pack_grid(g), note, r.params_dump
    return key, None, " | ".join(errs), None


def fly(items, workers: int, on_result=None):
    """items: iterable of (key, Job). Calls on_result(key, packed_grid_or_None, err, params_dump) as flights finish."""
    ctx = mp.get_context("fork")
    q = ctx.Manager().Queue()
    for s in range(workers):
        q.put(s)
    try:
        with ctx.Pool(workers, initializer=_init, initargs=(q,)) as pool:
            for key, g, err, dump in pool.imap_unordered(_work, items, chunksize=1):
                if on_result:
                    on_result(key, g, err, dump)
    finally:   # whatever happens, leave no simulator copy of ours running (they log ~2 GB a minute)
        from .sim import _clear_slot, SLOT_BASE
        for s in range(workers):
            _clear_slot(s + SLOT_BASE)
