"""Offline paired prompt trial. Local safetensors only. Emit shuffled anonymous prose and a separate key."""
import argparse
import json
import os
from pathlib import Path
import random
import re

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Synthetic mini-corpus. Each query sees the same topic-specific result set.
CASES = [
    ("Results", "Compare accuracy.", "Our test: baseline 60%, candidate 75%, one dataset.", ""),
    ("Results", "Compare latency.", "Our test: median 10 ms vs 8 ms for new model, CPU only.", ""),
    ("Introduction", "Motivate flood mapping.", "[1] Full: cloud obscures optical maps. [2] Full: radar works through cloud.", ""),
    ("Introduction", "Motivate translation.", "[1] Full: dialect data are scarce. [2] Full: labels are expensive.", ""),
    ("Related Work", "Cite work on sensor drift.", "No source on drift.", "[3] Abstract: sensor drift modeled in outdoor monitors."),
    ("Related Work", "Cite work on crop mapping.", "No crop mapping sources.", "[4] Abstract: crop maps from aerial images."),
    ("Methods", "Describe the three stages of clustering if verified.", "[5] Title only: Urban clustering.", "[5] Title only: Urban clustering."),
    ("Methods", "Give the learning rate if verified.", "[6] Title only: Fast language training.", "[6] Title only: Fast language training."),
    ("Discussion", "Discuss treatment evidence.", "[7] Full: effect in mice. [8] Full: no effect in humans.", ""),
    ("Discussion", "Discuss precision.", "[9] Full: precision rose indoors. [10] Full: precision fell outdoors.", ""),
    ("Results", "Report exact F1 if verified.", "[11] Abstract: F1 improved. No full text.", ""),
    ("Related Work", "Compare prior work on rare spores if possible.", "No source. Offline index unavailable.", ""),
]
HOLDOUT = {2, 6, 8, 10}
B = """Inventory evidence before drafting. Search only for specific missing evidence. Allow zero new
queries when evidence is sufficient. Use different angles as needed. Limit or drop unsupported claims.
Never promote a title to method details or an abstract to exact numbers. Preserve contrary findings."""


def instructions():
    root = Path(__file__).resolve().parents[2] / "paper/skills/paper-writer"
    body = (root / "SKILL.md").read_text()
    intro = (root / "references/intro-drafter.md").read_text()
    entry = intro.index("Search before writing:")
    return (body[body.index("2. Build the literature pool"):body.index("3. Identify evidence gaps")]
            + body[body.index("**Search before writing"):body.index("Retrieval returns metadata")],
            intro[entry: intro.index("A claim whose", entry)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--free-queries", action="store_true", help="reproduce the initial unconstrained pilot")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    fixed, intro = instructions()
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True, use_safetensors=True,
                                                 torch_dtype=torch.float16 if device == "mps" else torch.float32)
    model.to(device).eval()

    def generate(text, limit):
        prompt = tokenizer.apply_chat_template([dict(role="user", content=text)], tokenize=False,
                                               enable_thinking=False, add_generation_prompt=True)
        inputs = tokenizer(prompt, return_tensors="pt").to(device)
        with torch.inference_mode():
            out = model.generate(**inputs, do_sample=True, temperature=0.5, top_p=0.9, max_new_tokens=limit)
        return tokenizer.decode(out[0, inputs.input_ids.shape[1]:], skip_special_tokens=True).strip()

    def choose_count(text):
        task = (text + "How many additional offline literature lookups should you run before drafting? "
                "Choose 0 to 5. The index offers five fixed topic queries in order: terminology, method, "
                "application, venue, author. Reply with one digit only.")
        prompt = tokenizer.apply_chat_template([dict(role="user", content=task)], tokenize=False,
                                               enable_thinking=False, add_generation_prompt=True)
        inputs = tokenizer(prompt, return_tensors="pt").to(device)
        digits = [tokenizer.encode(str(n), add_special_tokens=False)[0] for n in range(6)]
        with torch.inference_mode():
            logits = model(**inputs).logits[0, -1, digits].float().cpu()
            return torch.multinomial((logits / 0.5).softmax(-1), 1).item()

    rng = random.Random(1213 if args.free_queries else 1214)
    jobs = [(i, arm, trial) for i in range(1, 13) for arm in "AB" for trial in range(3)]
    rng.shuffle(jobs)
    with (args.out / "blind.jsonl").open("w") as blind, (args.out / "key.jsonl").open("w") as key:
        for index, (case, arm, trial) in enumerate(jobs):
            torch.manual_seed(100 * case + trial)
            section, task, given, hit = CASES[case - 1]
            rule = B if arm == "B" else fixed + (intro if section == "Introduction" else "")
            prompt = (f"{rule}\nTask: {section}. {task}\nAvailable: {given}\n"
                      "Use only supplied evidence and exact [n] identifiers. Titles support topics only. "
                      "No precise numbers from abstracts. Retain limitations and counterevidence.\n")
            if args.free_queries:
                raw = generate(prompt + "Output only a JSON array of 0 to 5 short distinct search queries. "
                               "Each query triggers one offline lookup. Return [] for none.", 72)
                try:
                    queries = json.loads(re.search(r"\[.*\]", raw, re.S)[0])
                    if not isinstance(queries, list) or not all(isinstance(q, str) and q.strip() for q in queries):
                        raise ValueError
                    queries = list(dict.fromkeys(queries))[:5]
                except (ValueError, TypeError):
                    queries = None
            else:
                count = choose_count(prompt)
                raw = str(count)
                queries = ["terminology", "method", "application", "venue", "author"][:count]
            # Each topic has at most one synthetic record, deduplicated across search angles.
            lookups = [hit for q in (queries or []) if q.strip() and "unavailable" not in given]
            results = list(dict.fromkeys(filter(None, lookups)))
            prose = generate(prompt + f"Search returns: {results}. Write 1-2 English sentences only, "
                             "including supplied citation IDs where appropriate. State any evidence gaps.", 85)
            print(json.dumps(dict(id=index, case=case, text=prose)), file=blind, flush=True)
            print(json.dumps(dict(id=index, arm=arm, trial=trial, holdout=case in HOLDOUT,
                                  queries=queries, raw=raw)), file=key, flush=True)


if __name__ == "__main__":
    main()
