from pydantic import BaseModel, Field
from typing import Annotated, Optional


class ListClientsInput(BaseModel):
    limit: Annotated[int, Field(ge=1, le=100, default=50)]


class GetClientInput(BaseModel):
    id: int


class ListRecipientsInput(BaseModel):
    limit: Annotated[int, Field(ge=1, le=100, default=50)]


class ListContractorsInput(BaseModel):
    limit: Annotated[int, Field(ge=1, le=100, default=50)]


class ListAppointmentsInput(BaseModel):
    start: Optional[str] = None
    finish: Optional[str] = None
    limit: Annotated[int, Field(ge=1, le=100, default=50)]


class CreateAppointmentInput(BaseModel):
    service: int
    start: str
    finish: str
    topic: Optional[str] = None


class ListServicesInput(BaseModel):
    limit: Annotated[int, Field(ge=1, le=100, default=50)]


class CreateClientInput(BaseModel):
    first_name: str
    last_name: str
    email: Optional[str] = None
