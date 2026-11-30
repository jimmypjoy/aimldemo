import logging
import os
import time

from google import genai
from google.genai import types
from openai import OpenAI

from models.llm.llm_request import LLMRequest
from models.llm.llm_response import LLMResponse

logger = logging.getLogger(__name__)

# Gemini calls are traced with no code by opentelemetry-instrumentation-google-genai:
# one gen_ai span per call with model, token usage and errors, plus the
# gen_ai.client.operation.duration / gen_ai.client.token.usage metrics.
# OpenAI calls use the Responses API, which the pinned
# opentelemetry-instrumentation-openai-v2 (2.3b0) does not patch, so they only
# show up as the httpx client span (POST /v1/responses), without gen_ai data.
_openai_client = OpenAI()
_genai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class LLMClient:

    def invoke_llm(self, request: LLMRequest) -> LLMResponse:
        logger.info("LLMClient.invoke_llm ENTRY | model_family=%s model=%s user_role=%s",
                    request.llm_model.family, request.llm_model.model_name, request.user_role)

        if request.llm_model.family == "GEMINI":
            response = self._invoke_gemini(request)
        else:
            response = self._invoke_gpt(request)

        logger.info("LLMClient.invoke_llm EXIT | success=%s response_time=%.3fs",
                    response.success, response.response_time)
        return response

    def _invoke_gpt(self, request: LLMRequest) -> LLMResponse:
        logger.info("_invoke_gpt ENTRY | model=%s", request.llm_model.model_name)
        start = time.perf_counter()
        messages = [
            {"role": "system", "content": request.prompt},
            {"role": request.user_role, "content": request.query},
        ]

        try:
            logger.info("Sending request to OpenAI | model=%s messages=%s use_web_search=%s",
                        request.llm_model.model_name, messages, request.use_web_search)

            tools = [{"type": "web_search"}] if request.use_web_search else []
            response = _openai_client.responses.create(
                model=request.llm_model.model_name,
                input=messages,
                tools=tools,
            )
            response_text = response.output_text
            elapsed = time.perf_counter() - start

            logger.info("Received response from OpenAI | model=%s response_time=%.3fs response_preview=%.100s",
                        request.llm_model.model_name, elapsed, response_text)

            return LLMResponse(
                llm_response=response_text,
                llm_model=request.llm_model,
                response_time=elapsed,
                success=True,
            )
        except Exception as exc:
            elapsed = time.perf_counter() - start
            logger.error("_invoke_gpt FAILED | model=%s response_time=%.3fs error=%s",
                         request.llm_model.model_name, elapsed, exc, exc_info=True)

            return LLMResponse(
                llm_response="",
                llm_model=request.llm_model,
                response_time=elapsed,
                success=False,
                exception_message=str(exc),
            )

    def _invoke_gemini(self, request: LLMRequest) -> LLMResponse:
        logger.info("_invoke_gemini ENTRY | model=%s use_web_search=%s",
                    request.llm_model.model_name, request.use_web_search)
        start = time.perf_counter()

        config = types.GenerateContentConfig(system_instruction=request.prompt)
        if request.use_web_search:
            # Grounding with Google Search: Gemini runs the searches itself and
            # answers from the results.
            config.tools = [types.Tool(google_search=types.GoogleSearch())]

        try:
            response = _genai_client.models.generate_content(
                model=request.llm_model.model_name,
                contents=request.query,
                config=config,
            )
            response_text = response.text
            elapsed = time.perf_counter() - start

            logger.info("Received response from Gemini | model=%s response_time=%.3fs response_preview=%.100s",
                        request.llm_model.model_name, elapsed, response_text)

            return LLMResponse(
                llm_response=response_text,
                llm_model=request.llm_model,
                response_time=elapsed,
                success=True,
            )
        except Exception as exc:
            elapsed = time.perf_counter() - start
            logger.error("_invoke_gemini FAILED | model=%s response_time=%.3fs error=%s",
                         request.llm_model.model_name, elapsed, exc, exc_info=True)

            return LLMResponse(
                llm_response="",
                llm_model=request.llm_model,
                response_time=elapsed,
                success=False,
                exception_message=str(exc),
            )
