from typing import List, Union

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from pydantic import BaseModel, ConfigDict


class ChatInputType(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    input: List[Union[HumanMessage, AIMessage, SystemMessage]]
