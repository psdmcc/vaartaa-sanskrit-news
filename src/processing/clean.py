"""
Text cleaning utilities.

These functions perform lightweight normalization while preserving the
lexical content of transcripts. They are intentionally conservative so
that downstream linguistic analyses remain reproducible.
"""

import re
from pandas import DataFrame

# Precompiled regular expressions
WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """
    Normalize whitespace in a text string.

    Parameters
    ----------
    text : str
        Input transcript.

    Returns
    -------
    str
        Cleaned transcript with collapsed whitespace.
    """
    if not isinstance(text, str):
        return ""

    text = WHITESPACE_RE.sub(" ", text)
    return text.strip()


def normalize_corpus(
    df: DataFrame,
    text_column: str = "transcript",
) -> DataFrame:
    """
    Apply text normalization to a corpus.

    Parameters
    ----------
    df : pandas.DataFrame
        Corpus dataframe.

    text_column : str
        Name of the column containing text.

    Returns
    -------
    pandas.DataFrame
        Copy of the dataframe with normalized text.
    """
    df = df.copy()

    if text_column not in df.columns:
        raise KeyError(
            f"Column '{text_column}' not found in dataframe."
        )

    df[text_column] = df[text_column].apply(clean_text)

    return df
