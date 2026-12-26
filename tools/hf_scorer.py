"""Best-effort Hugging Face scorer (4-bit). NOT verified on your two models.
If your own validated code in colab_next.py differs, write a 10-line custom scorer
(class Scorer(model_id) with .score(prompt, meta) and .close()) and pass --scorer path/to/it.py.
"""
import hashlib

MARKERS = [("<think>", "</think>"), ("<|think|>", "<channel|>")]


def thinking_is_open(text):
    for o, c in MARKERS:
        if o in text and text.rfind(o) > text.rfind(c):
            return True
    return False


class HFScorer:
    def __init__(self, model_id, quant="4bit"):
        import torch, transformers
        from transformers import AutoTokenizer, BitsAndBytesConfig
        self.torch = torch
        model_id, _, rev = model_id.partition("@")          # repo@revision pins the weights
        self.tok = AutoTokenizer.from_pretrained(model_id, revision=rev or None)
        kw = dict(device_map="auto", torch_dtype=torch.float16, revision=rev or None)
        if quant == "4bit":
            kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16,
                                                           bnb_4bit_quant_type="nf4")
        elif quant == "8bit":
            kw["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
        last = None
        for cls in ("AutoModelForCausalLM", "AutoModelForMultimodalLM"):
            if hasattr(transformers, cls):
                try:
                    self.model = getattr(transformers, cls).from_pretrained(model_id, **kw)
                    break
                except Exception as e:
                    last = e
        else:
            raise RuntimeError(f"could not load {model_id}: {last}")
        self.model.eval()
        ids = []
        for L in ("A", "B"):
            e = self.tok.encode(L, add_special_tokens=False)
            if len(e) != 1:
                raise RuntimeError(f"letter {L} is not a single token: {e}")
            ids.append(e[0])
        self.ida, self.idb = ids

    def render(self, prompt):
        msgs = [{"role": "user", "content": prompt}]
        try:
            return self.tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False, enable_thinking=False)
        except TypeError:
            return self.tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)

    def score(self, prompt, meta):
        t = self.render(prompt)
        enc = self.tok(t, return_tensors="pt", add_special_tokens=False).to(self.model.device)
        with self.torch.no_grad():
            lg = self.model(**enc).logits[0, -1].float()
        probs = self.torch.softmax(lg, dim=-1)
        return dict(logit_A=lg[self.ida].item(), logit_B=lg[self.idb].item(),
                    p_letters=(probs[self.ida] + probs[self.idb]).item(),
                    thinking_open=thinking_is_open(t),
                    chat_template_sha1=hashlib.sha1(t.split(prompt)[0].encode()).hexdigest()[:12])

    def close(self):
        import gc
        del self.model
        gc.collect()
        if self.torch.cuda.is_available():
            self.torch.cuda.empty_cache()
