from dt1h.sim import Job, run_many
base = [(0.0, ("takeoff", 20.0)), (15.0, ("goto", 100.0, 0.0, 40.0, 8.0)), (40.0, ("hold",))]
jobs = [Job(base, 30.0, tag="nominal"),
        Job(base, 30.0, params={"SIH_T_MAX": 0.8 * 5.0, "SIH_MASS": 1.1 * 1.0}, tag="aged: thrust -20%, mass +10%")]
for r in run_many(jobs, 2):
    if not r.ok: print(r.tag, r.error); continue
    hover = r.motors[(r.mt > 45)].mean(); climb = r.motors[(r.mt > 16) & (r.mt < 22)].mean()
    print(f"{r.tag}: mean motor command in hover {hover:.3f}, in climb {climb:.3f}, max alt {-r.pos[:,2].min():.1f} m")
