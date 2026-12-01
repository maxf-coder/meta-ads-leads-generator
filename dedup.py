import pandas as pd

df = pd.read_excel("clean.xlsx", dtype={"pageId": str, "adArchiveId": str})

link_cols = ["snapshot/linkUrl", "snapshot/caption"] + [
    c for c in df.columns if "cards/" in c or "extraLinks" in c
]
df["all_links"] = df[link_cols].apply(
    lambda r: " | ".join(sorted({str(v) for v in r if pd.notna(v)})), axis=1
)

out = df.groupby("pageId").agg(
    pageName=("pageName", "first"),
    pageUrl=("snapshot/pageProfileUri", "first"),
    category=("snapshot/pageCategories/0", "first"),
    likes=("snapshot/pageLikeCount", "first"),
    first_ad_start=("startDate", "min"),
    ads_count=("adArchiveId", "count"),
    ctas=("snapshot/ctaType", lambda s: ", ".join(sorted(set(s.dropna())))),
    all_links=("all_links", lambda s: " | ".join(sorted({x for v in s for x in v.split(" | ") if x}))),
).reset_index()

out["first_ad_start"] = pd.to_datetime(out["first_ad_start"], unit="s")
out.to_excel("pages.xlsx", index=False)