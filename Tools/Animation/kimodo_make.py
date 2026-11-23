"""Beweging maken met Kimodo (NVIDIA, tekst -> beweging) op een kaart met 8 GB (RTX 2070 Super).

Kimodo (C:/ExoTools/kimodo, eigen venv) codeert de tekst met LLM2Vec op Llama-3-8B: in bf16 16 GB, past niet in 8 GB
VRAM en niet naast Windows in 16 GB werkgeheugen. Dit script laadt dat tekstmodel in 4-bit (bitsandbytes NF4, ~5,5 GB)
op de GPU en roept daarna gewoon `kimodo.scripts.generate` aan. Onderzoek en licenties: docs/research/ANIMATIES_MAKEN.md.

Eén beweging:
  C:/ExoTools/kimodo/.venv/Scripts/python.exe Tools/Animation/kimodo_make.py "A man saws a plank." --duration 6 \
      --output Saved/Kimodo/zagen --bvh --bvh_standard_tpose --seed 1
Alle opdrachten uit kimodo_prompts.json (alleen wat nog niet bestaat):
  C:/ExoTools/kimodo/.venv/Scripts/python.exe Tools/Animation/kimodo_make.py --all [--force] [--only naam,naam]
Nodig: toegang tot meta-llama/Meta-Llama-3-8B-Instruct op Hugging Face + token in ~/.cache/huggingface/token.
"""
import json
import os
import sys
import time
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Saved" / "Kimodo"
MODEL = "Kimodo-SOMA-RP-v1.2"          # NVIDIA Open Model License (commercieel toegestaan); niet de SMPLX-variant

os.environ.setdefault("TEXT_ENCODER_MODE", "local")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")


def patch_text_encoder_4bit():
    import torch
    from transformers import BitsAndBytesConfig

    import transformers.modeling_utils as mu
    from kimodo.model.llm2vec import llm2vec as l2v

    # transformers 5.1 laadt de LoRA-adapter van het mntp-model automatisch mee; de 'warmup' van de CUDA-geheugenpool
    # struikelt dan over de 4-bit-gewichten ("`weight` is not an nn.Module"). Alleen een snelheidsstap: uitschakelen.
    mu.caching_allocator_warmup = lambda *a, **k: None
    orig = l2v.LLM2Vec.from_pretrained.__func__

    def from_pretrained(cls, *args, **kwargs):
        kwargs["torch_dtype"] = torch.float16          # Turing (RTX 20xx) heeft geen snelle bf16
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True)
        kwargs["device_map"] = {"": 0}
        kwargs["low_cpu_mem_usage"] = True
        model = orig(cls, *args, **kwargs)
        model.to = types.MethodType(lambda self, *a, **k: self, model)   # 4-bit kan niet verplaatst worden
        return model

    l2v.LLM2Vec.from_pretrained = classmethod(from_pretrained)


def run_generate(argv):
    from kimodo.scripts import generate
    sys.argv = ["kimodo_gen", *argv]
    generate.main()


def main():
    args = sys.argv[1:]
    patch_text_encoder_4bit()
    if "--all" not in args:
        if "--model" not in args:
            args += ["--model", MODEL]
        run_generate(args)
        return
    force = "--force" in args
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    prompts = json.loads((Path(__file__).with_name("kimodo_prompts.json")).read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, p in prompts.items():
        if name.startswith("_") or (only and name not in only):
            continue
        stem = OUT / name
        if not force and (stem.with_suffix(".bvh").exists() or stem.is_dir()):
            print(f"[EW] kimodo: {name} bestaat al")
            continue
        argv = [p["prompt"], "--model", p.get("model", MODEL), "--duration", str(p.get("duration", 5.0)),
                "--num_samples", str(p.get("samples", 1)), "--seed", str(p.get("seed", 1)),
                "--output", str(stem), "--bvh", "--bvh_standard_tpose"]
        t = time.time()
        run_generate(argv)
        print(f"[EW] kimodo: {name} klaar in {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
