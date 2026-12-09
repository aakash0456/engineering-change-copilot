from pydantic import BaseModel


class Change(BaseModel):
    field: str
    from_value: str | None = None
    to_value: str


class ChangeRequest(BaseModel):
    customer: str | None = None
    part_number: str | None = None
    changes: list[Change]
    missing_info: list[str] = []
    questions_for_customer: list[str] = []

