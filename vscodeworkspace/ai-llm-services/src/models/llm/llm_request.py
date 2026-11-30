from typing import Optional

from pydantic import BaseModel, field_validator

from llm.enums.llm_enum import LLMModel

# Used when the caller does not name a model (e.g. the mcp-demo market cap
# tool, which only asks for use_web_search).
DEFAULT_LLM_MODEL = LLMModel.GPT_4_1


class LLMRequest(BaseModel):
    query: str
    prompt: Optional[str] = ""
    llm_model: LLMModel = DEFAULT_LLM_MODEL
    user_role: Optional[str] = "user"
    # Web search runs as a tool: OpenAI's web_search (Responses API) on the
    # GPT path, Grounding with Google Search on the Gemini path.
    use_web_search: bool = False

    @field_validator("llm_model", mode="before")
    @classmethod
    def parse_llm_model(cls, v):
        if isinstance(v, LLMModel):
            return v
        if isinstance(v, str):
            try:
                return LLMModel[v]          # match by key e.g. "GPT_4_1"
            except KeyError:
                pass
            for model in LLMModel:
                if model.model_name == v:   # match by value e.g. "gpt-4.1"
                    return model
        raise ValueError(f"Invalid LLM model: {v!r}")
