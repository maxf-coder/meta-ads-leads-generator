import pandas as pd

keep = ["pageId", "pageName", "snapshot/pageProfileUri",
        "snapshot/pageCategories/0", "snapshot/pageCategories/1", "snapshot/pageCategories/2",
        "snapshot/pageLikeCount", "startDate", "isActive",
        "snapshot/linkUrl", "snapshot/caption",
        *[f"snapshot/cards/{i}/linkUrl" for i in range(6)],
        *[f"snapshot/extraLinks/{i}" for i in range(3)],
        "snapshot/ctaType", "snapshot/body/text", "snapshot/title", "adArchiveId"]

df = pd.read_excel("raw_data.xlsx")
df[[c for c in keep if c in df.columns]].to_excel("clean.xlsx", index=False)