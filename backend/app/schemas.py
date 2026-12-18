from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    title: str = Field(default="", max_length=300)
    article: str = Field(..., min_length=20)
    comments: list[str] = Field(default_factory=list)


class SentimentSummary(BaseModel):
    label: str
    score: float
    positive: int
    neutral: int
    negative: int


class PredictionResponse(BaseModel):
    fake_news_label: str
    fake_news_confidence: float
    ai_origin_label: str
    ai_origin_confidence: float
    sentiment: SentimentSummary
    final_risk_score: float
    explanation: list[str]
    model_version: str
