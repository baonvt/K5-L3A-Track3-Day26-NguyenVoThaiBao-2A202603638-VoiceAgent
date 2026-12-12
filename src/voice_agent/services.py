"""Factory tạo service STT / LLM / TTS / VAD từ AgentConfig.

Muốn thêm provider mới: thêm nhánh trong hàm tương ứng, thêm tên vào
``*_PROVIDERS`` trong config.py, thêm API key vào ``API_KEY_ENV`` và viết test.
Constructor của Pipecat không mở kết nối mạng, nên test được với key giả.
"""

from __future__ import annotations

from typing import Any

from .config import AgentConfig


def _language(code: str):
    from pipecat.transcriptions.language import Language

    return Language(code)


def _drop_empty(**kwargs: Any) -> dict[str, Any]:
    return {k: v for k, v in kwargs.items() if v not in (None, "")}


def build_stt(cfg: AgentConfig):
    model = cfg.model_for("stt")
    if cfg.stt_provider == "faster-whisper":
        from pipecat.services.whisper.stt import WhisperSTTService

        return WhisperSTTService(
            device="cpu", compute_type="int8",
            settings=WhisperSTTService.Settings(
                model=model, language=_language(cfg.language),
                initial_prompt=cfg.stt_prompt or None,
            ),
        )
    if cfg.stt_provider == "openai":
        from pipecat.services.openai.stt import OpenAISTTService

        return OpenAISTTService(
            **_drop_empty(api_key=cfg.api_key("openai", "stt"), base_url=cfg.stt_base_url),
            settings=OpenAISTTService.Settings(
                **_drop_empty(model=model, language=_language(cfg.language), prompt=cfg.stt_prompt)
            ),
        )
    if cfg.stt_provider == "deepgram":
        from pipecat.services.deepgram.stt import DeepgramSTTService

        return DeepgramSTTService(
            api_key=cfg.api_key("deepgram", "stt"),
            settings=DeepgramSTTService.Settings(
                **_drop_empty(model=model, language=_language(cfg.language))
            ),
        )
    raise ValueError(f"STT provider không hỗ trợ: {cfg.stt_provider}")


def build_llm(cfg: AgentConfig, system_instruction: str):
    common = _drop_empty(
        model=cfg.model_for("llm"),
        system_instruction=system_instruction,
        temperature=cfg.llm_temperature,
        max_tokens=cfg.llm_max_tokens,
    )
    if cfg.llm_provider == "openai":
        from pipecat.services.openai.llm import OpenAILLMService

        service = OpenAILLMService(
            **_drop_empty(api_key=cfg.api_key("openai", "llm"), base_url=cfg.llm_base_url),
            settings=OpenAILLMService.Settings(**common),
        )
        # Pipecat currently does not expose the SDK's request timeout in Settings.
        service._client = service._client.with_options(timeout=cfg.llm_timeout_secs, max_retries=0)
        return service
    if cfg.llm_provider == "anthropic":
        from pipecat.services.anthropic.llm import AnthropicLLMService

        return AnthropicLLMService(
            api_key=cfg.api_key("anthropic", "llm"),
            settings=AnthropicLLMService.Settings(**common),
        )
    raise ValueError(f"LLM provider không hỗ trợ: {cfg.llm_provider}")


def build_tts(cfg: AgentConfig):
    model = cfg.model_for("tts")
    if cfg.tts_provider == "espeak-ng":
        from .speech import EspeakTTSService

        return EspeakTTSService(voice=cfg.tts_voice, speed=cfg.tts_speed)
    if cfg.tts_provider == "edge":
        from .speech import EdgeTTSService

        return EdgeTTSService(voice=cfg.tts_voice, speed=cfg.tts_speed)
    if cfg.tts_provider == "openai":
        if not model.startswith("gpt-realtime"):
            from pipecat.services.openai.tts import OpenAITTSService

            return OpenAITTSService(
                **_drop_empty(api_key=cfg.api_key("openai", "tts"), base_url=cfg.tts_base_url),
                settings=OpenAITTSService.Settings(
                    **_drop_empty(
                        model=model, voice=cfg.tts_voice, speed=cfg.tts_speed,
                        instructions=cfg.tts_instructions if model.startswith("gpt-") else "",
                    )
                ),
            )
        from pipecat.services.openai.tts import OpenAIRealtimeTTSService

        return OpenAIRealtimeTTSService(
            **_drop_empty(api_key=cfg.api_key("openai", "tts"), base_url=cfg.tts_base_url),
            settings=OpenAIRealtimeTTSService.Settings(
                **_drop_empty(
                    model=model,
                    voice=cfg.tts_voice,
                    language=_language(cfg.language),
                    speed=cfg.tts_speed,
                    instructions=cfg.tts_instructions,
                )
            ),
        )
    if cfg.tts_provider == "cartesia":
        from pipecat.services.cartesia.tts import CartesiaTTSService

        return CartesiaTTSService(
            api_key=cfg.api_key("cartesia", "tts"),
            settings=CartesiaTTSService.Settings(
                **_drop_empty(model=model, voice=cfg.tts_voice, language=_language(cfg.language))
            ),
        )
    raise ValueError(f"TTS provider không hỗ trợ: {cfg.tts_provider}")


def build_vad(cfg: AgentConfig):
    from pipecat.audio.vad.silero import SileroVADAnalyzer
    from pipecat.audio.vad.vad_analyzer import VADParams

    return SileroVADAnalyzer(
        params=VADParams(confidence=cfg.vad_confidence, stop_secs=cfg.vad_stop_secs)
    )
