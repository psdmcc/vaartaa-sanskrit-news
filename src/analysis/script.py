def detect_script(text):
    if not text:
        return "empty"

    devanagari = 0
    latin = 0
    meaningful_chars = 0

    for c in text:
        if c.isspace():
            continue

        meaningful_chars += 1

        if "\u0900" <= c <= "\u097F":
            devanagari += 1
        elif c.isascii() and c.isalpha():
            latin += 1

    if meaningful_chars == 0:
        return "empty"

    dev_ratio = devanagari / meaningful_chars
    lat_ratio = latin / meaningful_chars

    if dev_ratio > 0.4:
        return "deva-heavy"
    elif lat_ratio > 0.4:
        return "latin-heavy"
    else:
        return "mixed"
