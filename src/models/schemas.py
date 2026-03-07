from enum import Enum
from typing import Optional
from pydantic import BaseModel


class ActionType(str, Enum):  #Labels Each Step for sepecific action. 
    NAVIGATE = "navigate"
    CLICK = "click"
    ENTER_TEXT = "enter_text"
    FILTER = "filter"
    ASSERT = "assert"
    OTHER = "other"


class StepStatus(str, Enum):  #Tracks browser agent reports 
    SUCCESS = "COMPLETED_SUCCESSFULLY"
    FAILED = "VERIFICATION_FAILED"
    UNKNOWN = "UNKNOWN"


class PlannedStep(BaseModel):  #Objects which are outputs of logparsets 
    step_id: int
    is_assert: bool
    action_type: ActionType
    planned: str                        # Planner's next_step_summary
    reported: Optional[str] = None      # Browser's previous_step text
    reported_status: StepStatus = StepStatus.UNKNOWN
