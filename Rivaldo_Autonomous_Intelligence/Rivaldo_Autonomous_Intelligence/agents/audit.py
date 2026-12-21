from .quality import assess

def independent_audit(df, initial, id_col=None, date_col=None, required=None, ranges=None, categories=None):
    # Independent second pass: recompute from original data, not Agent 1's transformed output.
    second = assess(df.copy(deep=True), "independent_audit", id_col, date_col, required, ranges, categories)
    def key(x):
        return (x["rule_id"],x["variable"],x["row_number"],x["record_key"])
    a,b = {key(x):x for x in initial},{key(x):x for x in second}
    confirmed = [a[k] for k in a.keys() & b.keys()]
    disputed = [a[k] for k in a.keys() - b.keys()]
    missed = [b[k] for k in b.keys() - a.keys()]
    denominator = max(1,len(a.keys() | b.keys()))
    return {"confirmed":confirmed,"disputed":disputed,"missed":missed,
            "independent_findings":second,"agreement_rate":round(100*len(a.keys() & b.keys())/denominator,1),
            "agent1_count":len(initial),"independent_count":len(second),
            "method":"Independent recomputation against an unchanged copy of the original dataset."}
