import re
from collections import Counter
from math import log


def tokens(text):
    return re.findall(r"[\w+#]+", text.lower())


# Match whole names so JavaScript does not also count as Java.
TECH = {
    name.lower(): name for name in (
        "JavaScript|TypeScript|HTML|CSS|React|Angular|Vue|Node.js|Next.js|"
        "Tailwind CSS|Bootstrap|Python|FastAPI|Flask|Django|pandas|NumPy|"
        "pytest|Playwright|Selenium|Java|C++|C#|C|Rust|Golang|PHP|Kotlin|"
        "Swift|Ruby|SQL|SQLite|PostgreSQL|MySQL|MongoDB|Redis|REST API|"
        "GraphQL|Git|GitHub|Linux|Docker|Kubernetes|AWS|Azure|GCP|"
        "Excel|Power BI|Tableau|Figma|TensorFlow|PyTorch|scikit-learn"
    ).split("|")
}
TECH_PATTERN = re.compile(
    r"(?<![\w+#])(?:" + "|".join(map(re.escape, TECH)) + r")(?![\w+#])",
    re.IGNORECASE
)


def technologies(text):
    return list(dict.fromkeys(TECH[m.group().lower()] for m in TECH_PATTERN.finditer(text)))


def skills_question(question):
    # Keep targeted searches like "Does she have Python skills?" specific.
    words = set(tokens(question))
    topics = {"skill", "skills", "technologies", "tools", "stack", "languages", "frameworks"}
    fillers = set("what which are is the a list show me tell about all of his her their "
                  "candidate candidates s this he she they have has does do know knows "
                  "use uses used can work with technical tech programming coding software "
                  "mentioned in resume profile main relevant key and".split())
    return bool(words & topics) and not (words - topics - fillers)


def search(resume, question):
    chunks = []
    for number, page in enumerate(resume.split("\f"), 1):
        words = page.split()
        for start in range(0, len(words), 90):
            part = " ".join(words[start:start + 110])
            if tokens(part):
                chunks.append({"page": number, "text": part})

    if not chunks:
        return []
    if skills_question(question):
        relevant = []
        for chunk in chunks:
            names = technologies(chunk["text"])
            if names or re.search(r"\b(skills?|technologies|tech stack|tools)\b", chunk["text"], re.I):
                relevant.append((len(names), chunk))
        relevant.sort(key=lambda item: item[0], reverse=True)
        return [chunk for _, chunk in relevant[:3]]

    docs = [tokens(chunk["text"]) for chunk in chunks]
    query = tokens(question)
    # BM25+ with delta=0, k1=1.5 and b=0.75.
    frequency = Counter(word for doc in docs for word in set(doc))
    average = sum(map(len, docs)) / len(docs)
    scores = []
    for doc in docs:
        counts = Counter(doc)
        length_penalty = 1.5 * (0.25 + 0.75 * len(doc) / average)
        scores.append(sum(
            log((len(docs) + 1) / frequency[word])
            * 2.5 * counts[word] / (counts[word] + length_penalty)
            for word in query if word in counts
        ))
    order = sorted(range(len(docs)), key=lambda i: -scores[i])
    return [chunks[i] for i in order if scores[i] > 0][:3]
