from pydantic import BaseModel

class StateBase(BaseModel):
    country_id: int
    name: str
    code: str | None = None

class StateCreate(StateBase):
    pass

class StateUpdate(StateBase):
    is_active: bool | None = None

class StateResponse(StateBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True