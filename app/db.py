from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import os

_client: Optional[AsyncIOMotorClient] = None
_master_db = None

async def get_db_client(uri: str):
    global _client, _master_db
    if _client is None:
        _client = AsyncIOMotorClient(uri)
    return _client

def get_master_db(db_name: str = "master_db"):
    global _client, _master_db
    if _client is None:
        raise RuntimeError("DB client not initialized. Ensure startup event ran.")
    _master_db = _client[db_name]
    return _master_db

async def create_org_collection(master_db_name: str, collection_name: str):
    client = _client
    db = client[master_db_name]
    # create collection by inserting a placeholder doc and deleting it
    if collection_name in await db.list_collection_names():
        return
    col = db[collection_name]
    await col.insert_one({"_meta_init": True})
    await col.delete_many({})

async def rename_org_collection(master_db_name: str, old_name: str, new_name: str):
    client = _client
    db = client[master_db_name]
    # copy all docs from old to new then drop old
    if new_name in await db.list_collection_names():
        raise RuntimeError("Target collection already exists")
    old_col = db[old_name]
    new_col = db[new_name]
    cursor = old_col.find({})
    docs = []
    async for d in cursor:
        docs.append(d)
    if docs:
        await new_col.insert_many(docs)
    await old_col.drop()

async def delete_org_collection(master_db_name: str, collection_name: str):
    client = _client
    db = client[master_db_name]
    if collection_name in await db.list_collection_names():
        await db[collection_name].drop()
