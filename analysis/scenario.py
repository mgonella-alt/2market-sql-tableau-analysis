"""So what: how much ad reach could be saved by limiting Instagram and Facebook to higher-income customers?
Usage: python analysis/scenario.py

Assumption: past conversions repeat, and customers can be targeted by income (or a close proxy)."""


def scenario(d):
    hi = d[d.fifth >= 3]
    before = int(d.Instagram_ad.sum() + d.Facebook_ad.sum())
    kept = int(hi.Instagram_ad.sum() + hi.Facebook_ad.sum())
    return {"customers": len(d), "targeted": len(hi), "reach_saved_pct": (1 - len(hi) / len(d)) * 100, "income_from": hi.Income.min(),
            "conversions": before, "kept": kept, "kept_pct": kept / before * 100}


def sentence(s):
    return (f"Showing Instagram and Facebook ads only to the {s['targeted']} customers in the top 40% by income (about {s['income_from']:,.0f} and over) "
            f"would cut the audience by {s['reach_saved_pct']:.0f}% and still keep {s['kept']} of {s['conversions']} conversions ({s['kept_pct']:.0f}%).")


if __name__ == "__main__":
    from p_2market import load
    print(sentence(scenario(load())))
    print("Assumes past conversions repeat and customers can be targeted by income or a close proxy.")
