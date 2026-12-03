#!/usr/bin/env python3
"""Verify workload-specific OpenAI settings on the rendered DEV and PROD deployments."""
import subprocess
from pathlib import Path

import yaml


CHARTS = Path(__file__).resolve().parents[1] / "helm-charts"
TERRA = "gpt-6.1-terra"
SOL = "gpt-6.2-sol"
IMAGE = "gpt-image-2.5-flare"


def environment(chart, values, *overrides):
    command = ["helm", "template", chart, str(CHARTS / chart), "-s", "templates/deployment.yaml"]
    if values:
        command += ["-f", str(CHARTS / chart / f"values-{values}.yaml")]
    for override in overrides:
        command += ["--set", override]
    resource = yaml.safe_load(subprocess.check_output(command, text=True))
    entries = resource["spec"]["template"]["spec"]["containers"][0]["env"]
    return {entry["name"]: entry for entry in entries}


def verify(env, values, secrets=()):
    for name, value in values.items():
        assert env[name]["value"] == value, (name, env[name].get("value"), value)
    for name in secrets:
        ref = env[name]["valueFrom"]["secretKeyRef"]
        assert "value" not in env[name] and ref == {"name": "playsay-openai", "key": "api-key"}, name


verify(environment("api-gateway", "dev"), {
    "OPENAI_MATERIAL_DRAFT_MODEL": SOL, "OPENAI_MATERIAL_DRAFT_REASONING_EFFORT": "medium",
    "OPENAI_ANSWER_SUGGESTION_MODEL": TERRA, "OPENAI_ANSWER_SUGGESTION_REASONING_EFFORT": "low",
    "OPENAI_HTML_GAME_MODEL": TERRA, "OPENAI_HTML_GAME_REASONING_EFFORT": "low",
    "OPENAI_IMAGE_MODEL": IMAGE, "PLAYSAY_LESSON_TRANSLATION_MODEL": "gpt-realtime-translate",
}, ["OPENAI_API_KEY"])
verify(environment("game-adapter-service", "dev"), {
    "OPENAI_MODEL": SOL, "OPENAI_REASONING_EFFORT": "medium",
    "OPENAI_MAX_OUTPUT_TOKENS": "8192",
}, ["OPENAI_API_KEY"])
verify(environment("vocabulary-service", "dev"), {
    "PLAYSAY_VOCABULARY_OPENAI_MODEL": TERRA, "PLAYSAY_VOCABULARY_OPENAI_REASONING_EFFORT": "low",
    "PLAYSAY_VOCABULARY_MEDIA_MODEL": IMAGE,
}, ["PLAYSAY_VOCABULARY_OPENAI_API_KEY", "PLAYSAY_VOCABULARY_MEDIA_API_KEY"])

prod_gateway = environment("api-gateway", "prod")
verify(prod_gateway, {
    "OPENAI_MODEL": "gpt-5.6-sol", "OPENAI_MATERIAL_DRAFT_REASONING_EFFORT": "high",
    "OPENAI_ANSWER_SUGGESTION_REASONING_EFFORT": "low", "OPENAI_HTML_GAME_REASONING_EFFORT": "low",
    "OPENAI_IMAGE_MODEL": "gpt-image-1-mini", "PLAYSAY_LESSON_TRANSLATION_MODEL": "gpt-realtime-translate",
}, ["OPENAI_API_KEY"])
for name in ("OPENAI_MATERIAL_DRAFT_MODEL", "OPENAI_ANSWER_SUGGESTION_MODEL", "OPENAI_HTML_GAME_MODEL"):
    assert name not in prod_gateway, name
prod_game = environment("game-adapter-service", "prod")
verify(prod_game, {"OPENAI_MODEL": "gpt-5.6-sol", "OPENAI_REASONING_EFFORT": "medium"}, ["OPENAI_API_KEY"])
assert "OPENAI_MAX_OUTPUT_TOKENS" not in prod_game
verify(environment("vocabulary-service", "prod"), {
    "PLAYSAY_VOCABULARY_OPENAI_MODEL": "gpt-5.6-sol", "PLAYSAY_VOCABULARY_OPENAI_REASONING_EFFORT": "low",
    "PLAYSAY_VOCABULARY_MEDIA_MODEL": "gpt-image-1-mini",
}, ["PLAYSAY_VOCABULARY_OPENAI_API_KEY", "PLAYSAY_VOCABULARY_MEDIA_API_KEY"])

for target in ("dev", "prod"):
    verify(environment("worksheet-import-service", target), {
        "PLAYSAY_AI_OPENAI_MODEL": TERRA, "PLAYSAY_AI_WORKSHEET_REASONING": "low",
        "PLAYSAY_WORKSHEET_AI_REQUEST_TIMEOUT": "PT120S",
    })
    for enabled, drain in ((True, False), (False, True), (False, False)):
        tutor = environment("ai-tutor-service", target, f"openai.enabled={str(enabled).lower()}",
                            f"openai.drainExistingSessions={str(drain).lower()}")
        verify(tutor, {
            "PLAYSAY_AI_TUTOR_REALTIME_PROVIDER": "openai" if enabled else "stub",
            "PLAYSAY_AI_TUTOR_LIVE_MODEL": "gpt-live-1.1",
            "PLAYSAY_AI_TUTOR_LIVE_ASSESSMENT_MODEL": "gpt-6-luna",
            "PLAYSAY_AI_TUTOR_MINOR_ZDR_APPROVAL_REVISION": "",
            "PLAYSAY_AI_TUTOR_MINOR_ZDR_BELOW_AGE": "18",
            "PLAYSAY_AI_TUTOR_MINOR_AUDIO_POLICY_REVISION": "",
            "PLAYSAY_AI_TUTOR_MINOR_SAFETY_EVAL_REVISION": "",
        }, ["PLAYSAY_AI_TUTOR_OPENAI_API_KEY"] if enabled or drain else [])
        assert ("PLAYSAY_AI_TUTOR_OPENAI_API_KEY" in tutor) == (enabled or drain)

legacy = environment("api-gateway", None, "ai.openai.enabled=true", "ai.openai.model=legacy-model")
verify(legacy, {"OPENAI_MODEL": "legacy-model"})
assert not any(name in legacy for name in ("OPENAI_MATERIAL_DRAFT_MODEL", "OPENAI_ANSWER_SUGGESTION_MODEL", "OPENAI_HTML_GAME_MODEL"))
print("AI workload routing renders correctly for DEV, PROD and legacy gateway overrides.")
