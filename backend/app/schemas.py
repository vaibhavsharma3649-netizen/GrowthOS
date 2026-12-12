from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    org_id: str
    workspace_id: str
    email: str
    role: str
    created_at: datetime


class OrganizationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    created_at: datetime


class WorkspaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    org_id: str
    name: str
    created_at: datetime


class BrandOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    name: str
    website_url: str
    industry: str
    brand_voice: str
    positioning: str
    created_at: datetime


class OrgSignup(BaseModel):
    name: str
    email: str
    password: str
    workspace_name: str


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    user: UserOut


class OrgSignupResponse(BaseModel):
    org: OrganizationOut
    workspace: WorkspaceOut
    user: UserOut
    access_token: str


class WorkspaceCreate(BaseModel):
    name: str


class BrandCreate(BaseModel):
    workspace_id: str
    name: str
    website_url: str
    industry: str = ""
    brand_voice: str = ""
    positioning: str = ""
