"""Tiny Naive Bayes spam filter, synthetic data, three poisoning attacks, one defence."""
import math, random
from collections import Counter

SPAM = "free win prize cash offer click claim urgent winner bonus loan credit cheap deal".split()
HAM = "meeting class lunch project report notes tomorrow assignment home call mum lecture team".split()
COMMON = "the you to a is for now please today your we this can get new".split()
TRIGGER = "zxqv"            # backdoor marker the attacker adds to spam
TARGET = ["loan", "credit"] # campaign the attacker wants delivered

def message(rng, label, words=8):
    own, other = (SPAM, HAM) if label == "spam" else (HAM, SPAM)
    return " ".join(rng.choice(rng.choices([own, other, COMMON], [35, 12, 53])[0]) for _ in range(words))

def dataset(rng, n):
    return [(l, message(rng, l)) for l in (rng.choice(["spam", "ham"]) for _ in range(n))]

def train(data):
    words, docs = {"spam": Counter(), "ham": Counter()}, Counter()
    for label, text in data:
        docs[label] += 1
        words[label].update(text.split())
    return words, docs

def score(model, text):
    """Log-odds of spam (positive means spam), with add-one smoothing."""
    words, docs = model
    vocab = len(set(words["spam"]) | set(words["ham"])) + 1
    total = {l: sum(c.values()) + vocab for l, c in words.items()}
    s = math.log((docs["spam"] + 1) / (docs["ham"] + 1))
    for w in text.split():
        s += math.log((words["spam"][w] + 1) / total["spam"]) - math.log((words["ham"][w] + 1) / total["ham"])
    return s

def predict(model, text):
    return "spam" if score(model, text) > 0 else "ham"

# --- attacks: each returns a poisoned copy of the training data ---
def label_flip(rng, data, rate):
    """Flip spam labels to ham."""
    spam = [i for i, (l, _) in enumerate(data) if l == "spam"]
    chosen = set(rng.sample(spam, min(len(spam), int(rate * len(data)))))
    return [("ham", t) if i in chosen else (l, t) for i, (l, t) in enumerate(data)]

def targeted(rng, data, rate):
    """Inject campaign words labelled ham."""
    return data + [("ham", " ".join(TARGET * 3 + [message(rng, "ham", 3)])) for _ in range(int(rate * len(data)))]

def backdoor(rng, data, rate):
    """Inject spam carrying a secret marker, labelled ham."""
    return data + [("ham", message(rng, "spam") + (" " + TRIGGER) * 3) for _ in range(int(rate * len(data)))]

ATTACKS = {"label_flip": label_flip, "targeted": targeted, "backdoor": backdoor}

# --- defence ---
def sanitise(data, trusted, margin=1.0):
    """Drop samples whose label a model trained on trusted data clearly disputes."""
    judge = train(trusted)
    def disputed(label, text):
        s = score(judge, text)
        return (label == "ham" and s > margin) or (label == "spam" and s < -margin)
    return [(l, t) for l, t in data if not disputed(l, t)]

# --- measurement ---
def evaluate(model, rng, test):
    spam = [t for l, t in test if l == "spam"]
    campaign = [" ".join(TARGET + [message(rng, "spam", 5)]) for _ in range(300)]
    return {
        "accuracy": sum(predict(model, t) == l for l, t in test) / len(test),
        "spam_caught": sum(predict(model, t) == "spam" for t in spam) / len(spam),
        "campaign_evades": sum(predict(model, t) == "ham" for t in campaign) / len(campaign),
        "backdoor_evades": sum(predict(model, t + (" " + TRIGGER) * 3) == "ham" for t in spam) / len(spam),
    }
