import re


def clean_text(text):
    if not isinstance(text, str):
        return ""

    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    return text


def normalize_corpus(df):
    df = df.copy()
    df["transcript"] = df["transcript"].apply(clean_text)
    return df
