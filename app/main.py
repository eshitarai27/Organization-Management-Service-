from fastapi import FastAPI, HTTPException, Depends, status, Body
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Optional
import os
from .db import get_db_client, get_master_db, create_org_collection, rename_org_collection, delete_org_collection
from .auth import hash_password, verify_password, create_access_token, decode_access_token
from datetime import datetime
from bson.objectid import ObjectId

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://mongo:27017")
MASTER_DB = os.environ.get("MASTER_DB", "master_db")

app = FastAPI(title="Organization Management Service")

security = HTTPBearer()

class CreateOrgRequest(BaseModel):
    organization_name: str = Field(..., min_length=1)
    email: str
    password: str

class UpdateOrgRequest(BaseModel):
    organization_name: str = Field(..., min_length=1)
    new_organization_name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None

class AdminLoginRequest(BaseModel):
    email: str
    password: str

@app.on_event("startup")
async def startup_event():
    await get_db_client(MONGO_URI)

@app.post("/org/create")
async def create_org(payload: CreateOrgRequest):
    master_db = get_master_db(MASTER_DB)
    org_name = payload.organization_name.strip().lower()
    existing = await master_db["organizations"].find_one({"organization_name": org_name})
    if existing:
        raise HTTPException(status_code=400, detail="Organization already exists")
    # create dynamic collection name
    collection_name = f"org_{org_name}"
    # create collection (Mongo creates on first insert; we create explicitly)
    await create_org_collection(MASTER_DB, collection_name)
    # create admin user (store in master admins collection)
    hashed = hash_password(payload.password)
    admin_doc = {"email": payload.email.strip().lower(), "hashed_password": hashed, "org_collection": collection_name, "created_at": datetime.utcnow()}
    res = await master_db["admins"].insert_one(admin_doc)
    org_doc = {"organization_name": org_name, "collection_name": collection_name, "admin_id": res.inserted_id, "created_at": datetime.utcnow()}
    await master_db["organizations"].insert_one(org_doc)
    return {"success": True, "organization": {"organization_name": org_name, "collection_name": collection_name, "admin_id": str(res.inserted_id)}}

@app.get("/org/get")
async def get_org(organization_name: str):
    master_db = get_master_db(MASTER_DB)
    org_name = organization_name.strip().lower()
    org = await master_db["organizations"].find_one({"organization_name": org_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    org["admin_id"] = str(org["admin_id"])
    org["_id"] = str(org["_id"])
    return {"organization": org}

def require_auth(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return payload

@app.put("/org/update")
async def update_org(payload: UpdateOrgRequest, auth=Depends(require_auth)):
    master_db = get_master_db(MASTER_DB)
    org_name = payload.organization_name.strip().lower()
    org = await master_db["organizations"].find_one({"organization_name": org_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    # only allow if authenticated admin belongs to this org
    if auth.get("org_collection") != org["collection_name"]:
        raise HTTPException(status_code=403, detail="Forbidden")

    updates = {}
    if payload.new_organization_name:
        new_name = payload.new_organization_name.strip().lower()
        # check exists
        exists = await master_db["organizations"].find_one({"organization_name": new_name})
        if exists:
            raise HTTPException(status_code=400, detail="New organization name already exists")
        new_collection = f"org_{new_name}"
        # rename collection in DB (copy data then drop old)
        await rename_org_collection(MASTER_DB, org["collection_name"], new_collection)
        updates["organization_name"] = new_name
        updates["collection_name"] = new_collection
        # also update admin's org_collection
        await master_db["admins"].update_one({"_id": org["admin_id"]}, {"$set": {"org_collection": new_collection}})
    if payload.email or payload.password:
        admin_updates = {}
        if payload.email:
            admin_updates["email"] = payload.email.strip().lower()
        if payload.password:
            admin_updates["hashed_password"] = hash_password(payload.password)
        if admin_updates:
            await master_db["admins"].update_one({"_id": org["admin_id"]}, {"$set": admin_updates})

    if updates:
        await master_db["organizations"].update_one({"_id": org["_id"]}, {"$set": updates})

    return {"success": True, "updated_fields": list(updates.keys()) + (["admin_updates"] if (payload.email or payload.password) else [])}

@app.delete("/org/delete")
async def delete_org(organization_name: str = Body(...), auth=Depends(require_auth)):
    master_db = get_master_db(MASTER_DB)
    org_name = organization_name.strip().lower()
    org = await master_db["organizations"].find_one({"organization_name": org_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    # Only admin of that org can delete
    if auth.get("org_collection") != org["collection_name"]:
        raise HTTPException(status_code=403, detail="Forbidden")
    # delete dynamic collection and metadata
    await delete_org_collection(MASTER_DB, org["collection_name"])
    await master_db["admins"].delete_one({"_id": org["admin_id"]})
    await master_db["organizations"].delete_one({"_id": org["_id"]})
    return {"success": True, "deleted": org_name}

@app.post("/admin/login")
async def admin_login(payload: AdminLoginRequest):
    master_db = get_master_db(MASTER_DB)
    email = payload.email.strip().lower()
    admin = await master_db["admins"].find_one({"email": email})
    if not admin:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(payload.password, admin["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"admin_id": str(admin["_id"]), "org_collection": admin["org_collection"], "email": admin["email"]})
    return {"access_token": token, "token_type": "bearer"}
