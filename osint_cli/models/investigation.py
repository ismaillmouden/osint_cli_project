from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class TimelineEntry(BaseModel):
    source: str
    date: Optional[str]
    url: str
    snippet: str

class DomainIntel(BaseModel):
    whois_age_days: Optional[int]
    registrar: Optional[str]
    dns_records: Dict[str, List[str]]
    crt_sh_subdomains: int
    archive_snapshots: int

class MediaFindings(BaseModel):
    perceptual_hash: str
    exif_present: bool
    create_date: Optional[str]
    note: str

class PropagationSummary(BaseModel):
    earliest_poster: str
    total_mentions: int
    graph_centrality: float
    note: str

class Investigation(BaseModel):
    claim: str
    url: Optional[str] = None
    image_path: Optional[str] = None
    entities: List[str] = Field(default_factory=list)
    earliest_source: Optional[str] = None
    timeline: List[TimelineEntry] = Field(default_factory=list)
    domain_intel: Optional[DomainIntel] = None
    media_findings: Optional[MediaFindings] = None
    propagation: PropagationSummary = Field(default_factory=lambda: PropagationSummary(earliest_poster="N/A", total_mentions=0, graph_centrality=0.0, note="No data"))
    score: int = 0
    justification: str = ""
    confidence: str = "LOW"
    timestamp: datetime = Field(default_factory=datetime.utcnow)