"""Step classification system (StegoStep / StepPipeline) — ported from v4."""
from __future__ import annotations

import json

from pixelcrypt.constants import StepCategory, StepPhase


class StegoStep:
    __slots__ = (
        "algorithm",
        "category",
        "complexity",
        "data_in",
        "data_out",
        "description",
        "name",
        "phase",
        "step_num",
        "technical_detail",
    )

    def __init__(self, phase: StepPhase, category: StepCategory, step_num: int,
                 name: str, description: str, technical_detail: str,
                 data_in: str = "", data_out: str = "",
                 algorithm: str = "", complexity: str = ""):
        self.phase = phase
        self.category = category
        self.step_num = step_num
        self.name = name
        self.description = description
        self.technical_detail = technical_detail
        self.data_in = data_in
        self.data_out = data_out
        self.algorithm = algorithm
        self.complexity = complexity

    def __str__(self) -> str:
        return (f"  [{self.phase.value}] Step {self.step_num}: {self.name}\n"
                f"     Category : {self.category.value}\n"
                f"     Detail   : {self.description}\n"
                f"     Tech     : {self.technical_detail}\n"
                f"     Algo     : {self.algorithm}\n"
                f"     In/Out   : {self.data_in} → {self.data_out}")

    def to_dict(self) -> dict:
        return {
            "phase": self.phase.value, "category": self.category.value,
            "step": self.step_num, "name": self.name,
            "description": self.description,
            "technical_detail": self.technical_detail,
            "data_in": self.data_in, "data_out": self.data_out,
            "algorithm": self.algorithm, "complexity": self.complexity,
        }


class StepPipeline:
    def __init__(self, title: str = ""):
        self.title = title
        self.steps: list[StegoStep] = []

    def add(self, phase: StepPhase, category: StepCategory, name: str,
            description: str, technical_detail: str, data_in: str = "",
            data_out: str = "", algorithm: str = "", complexity: str = "") -> StepPipeline:
        self.steps.append(StegoStep(phase, category, len(self.steps) + 1, name,
                                    description, technical_detail,
                                    data_in, data_out, algorithm, complexity))
        return self

    def display(self, title: str = "") -> None:
        t = title or self.title
        print(f"\n  ╔══ STEP PIPELINE: {t} ══╗")
        for s in self.steps:
            print()
            print(s)
        print(f"\n  [✓] Pipeline complete — {len(self.steps)} steps executed.\n")

    def to_json(self) -> str:
        return json.dumps({"title": self.title,
                           "steps": [s.to_dict() for s in self.steps],
                           "total": len(self.steps)}, indent=2)

    def __len__(self) -> int:
        return len(self.steps)