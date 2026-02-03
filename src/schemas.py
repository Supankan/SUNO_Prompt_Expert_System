from pydantic import BaseModel, Field
from typing import List, Optional

class PromptOption(BaseModel):
    id: str
    label: str
    suno_token: str
    force_category: Optional[str] = None 
    param_type: Optional[str] = None
    
    # NEW: A list of IDs that cannot coexist with this option
    incompatible_with: List[str] = Field(default_factory=list)

# src/schemas.py (Update Category class)
class Category(BaseModel):
    id: str
    name: str
    options: List[PromptOption]
    priority: int
    ui_group: Optional[str] = "⚙️ Other"  # <--- New Field

class LogicRule(BaseModel):
    trigger_params: List[str]
    template: str
    priority_override: Optional[int] = None

class KnowledgeBase(BaseModel):
    categories: List[Category]
    rules: List[LogicRule] = Field(default_factory=list)