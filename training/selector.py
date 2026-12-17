"""Train and use a local language model that selects a source-backed answer."""

import threading
from pathlib import Path

import torch
from safetensors.torch import load_file, save_file
from torch import nn
from torch.nn import functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer


ROOT = Path(__file__).resolve().parents[1]
BASE_MODEL = ROOT / "model" / "base"
ADAPTER = ROOT / "model" / "mcw-selector.safetensors"
CHOICES = ("A", "B", "C", "D")
RANK = 8
LAYERS = 6


class LowRankLinear(nn.Module):
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.down = nn.Linear(base.in_features, RANK, bias=False)
        self.up = nn.Linear(RANK, base.out_features, bias=False)
        nn.init.zeros_(self.up.weight)

    def forward(self, value):
        return self.base(value) + 2 * self.up(self.down(value))


class CollegeSelector:
    def __init__(self, base=BASE_MODEL, threads=4):
        torch.set_num_threads(threads)
        self.tokenizer = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="right")
        self.model = AutoModelForCausalLM.from_pretrained(base, local_files_only=True, dtype=torch.float32)
        self.model.requires_grad_(False)
        for layer in self.model.model.layers[-LAYERS:]:
            for name in ("q_proj", "v_proj"):
                setattr(layer.self_attn, name, LowRankLinear(getattr(layer.self_attn, name)))
        self.option_ids = torch.tensor([self.tokenizer.encode(" " + letter, add_special_tokens=False)[-1] for letter in CHOICES])
        if len(set(self.option_ids.tolist())) != len(CHOICES):
            raise ValueError("Choice letters must map to distinct model tokens")
        self.lock = threading.Lock()

    def adapter_parameters(self):
        return {name: tensor for name, tensor in self.model.named_parameters() if tensor.requires_grad}

    def save(self, path=ADAPTER):
        weights = {name: tensor.detach().cpu().contiguous() for name, tensor in self.adapter_parameters().items()}
        temporary = path.with_suffix(".tmp")
        save_file(weights, temporary)
        temporary.replace(path)

    def load(self, path=ADAPTER):
        weights = load_file(path)
        params = self.adapter_parameters()
        if weights.keys() != params.keys():
            raise ValueError("Adapter parameters do not match this model")
        with torch.no_grad():
            for name, tensor in params.items():
                tensor.copy_(weights[name])
        self.model.eval()

    def tokenize(self, question, candidates):
        passages = [f"{letter}. {candidate['title']}: {' '.join(candidate['text'].split())[:350]}" for letter, candidate in zip(CHOICES, candidates, strict=False)]
        prompt = "Choose the MCW college source that answers the question. Choose D if the answer is missing.\n"
        prompt += f"Question: {question[:300]}\n" + "\n".join(passages) + "\nD. No answer in these sources.\nAnswer:"
        return self.tokenizer.encode(prompt, add_special_tokens=True)

    def logits(self, rows):
        batch = self.tokenizer.pad({"input_ids": rows}, padding=True, return_tensors="pt")
        hidden = self.model.model(**batch, use_cache=False).last_hidden_state
        last = batch["attention_mask"].sum(dim=1) - 1
        return F.linear(hidden[torch.arange(len(rows)), last], self.model.lm_head.weight[self.option_ids])

    def select(self, question, candidates):
        options = list(candidates[:3])
        if not options:
            return None
        with self.lock, torch.inference_mode():
            scores = self.logits([self.tokenize(question, options)])[0]
            scores[len(options):3] = -torch.inf
            choice = scores.argmax().item()
        return options[choice] if choice < len(options) else None
