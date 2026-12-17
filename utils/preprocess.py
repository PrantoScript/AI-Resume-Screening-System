"""Text preprocessing without scikit-learn."""
import re

STOP_WORDS = set("""
a an the and or but if while with to of in on for from by at as is are was
were be been being have has had do does did will would should can could may
might must this that these those it its i me my we our you your he she they
them their what which who whom where when why how all any both each few more
most other some such no nor not only own same so than too very
about above after again against am because before below between during into
through under until up down out off over then once here there
resume curriculum vitae cv responsibilities responsibility details company
name january february march april may june july august september october
november december
""".split())


def clean_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = [w for w in text.split() if len(w) > 2 and w not in STOP_WORDS]
    return " ".join(tokens)
