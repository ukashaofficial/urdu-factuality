"""Deterministic fake scorer for testing the pipeline (no GPU). Accuracy depends on the form."""
import hashlib, random, time

ACC = {"EN": 0.90, "UR": 0.70, "RU": 0.75, "RMIX": 0.62}


class MockScorer:
    def __init__(self, delay=0.0):
        self.delay = delay

    def score(self, prompt, meta):
        if self.delay:
            time.sleep(self.delay)
        r = random.Random(int(hashlib.md5(meta["key"].encode()).hexdigest(), 16))
        ok = r.random() < ACC[meta["form"]]
        gold = meta["gold_letter"]
        win = gold if ok else ("B" if gold == "A" else "A")
        m = r.uniform(0.5, 4.0)
        la, lb = (m, 0.0) if win == "A" else (0.0, m)
        return dict(logit_A=la, logit_B=lb, thinking_open=False, p_letters=0.99, chat_template_sha1="mock")

    def close(self):
        pass
