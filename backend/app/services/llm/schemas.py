from pydantic import BaseModel, Field


class Source(BaseModel):
    url: str
    title: str = ""
    fetched_at: str = ""
    excerpt: str = ""
    kind: str = "hypothesis"


class Competitor(BaseModel):
    name: str
    positioning: str
    evidence: str = ""
    confidence: float = 0.5


class Audience(BaseModel):
    name: str
    pain_points: list[str] = Field(default_factory=list)
    motivations: list[str] = Field(default_factory=list)


class Trend(BaseModel):
    title: str
    summary: str
    source_url: str = ""


class ResearchOutput(BaseModel):
    business_name: str
    positioning: str
    industry: str
    icp: str
    competitors: list[Competitor] = Field(default_factory=list)
    audiences: list[Audience] = Field(default_factory=list)
    trends: list[Trend] = Field(default_factory=list)
    opportunities: list[str] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    simulated: bool = True


class Concept(BaseModel):
    name: str
    angle: str
    copy_direction: str = ""
    hypothesis: str = ""
    source_finding: str = ""


class StrategyOutput(BaseModel):
    audiences: list[str] = Field(default_factory=list)
    messaging: list[str] = Field(default_factory=list)
    platforms: list[str] = Field(default_factory=list)
    kpis: list[str] = Field(default_factory=list)
    budget_split: dict[str, int] = Field(default_factory=dict)
    concepts: list[Concept] = Field(default_factory=list)
    experiments: list[str] = Field(default_factory=list)
    simulated: bool = True


class CopyVariant(BaseModel):
    headline: str
    body: str
    cta: str
    concept: str = ""
    research_finding: str = ""


class CopyOutput(BaseModel):
    variants: list[CopyVariant] = Field(default_factory=list)
    simulated: bool = True


class ScriptOutput(BaseModel):
    title: str
    hook: str
    beats: list[str] = Field(default_factory=list)
    shot_list: list[str] = Field(default_factory=list)
    captions: list[str] = Field(default_factory=list)
    cta: str = ""
    simulated: bool = True
