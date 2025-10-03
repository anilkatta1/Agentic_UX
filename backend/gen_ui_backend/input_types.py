from typing import List, Dict, Any, Union
from pydantic import BaseModel, ConfigDict


class ChatInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    input: Any  # Accept any input type
