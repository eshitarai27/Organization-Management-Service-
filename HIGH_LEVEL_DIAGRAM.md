# High level design and notes

## Architecture
- Single Master Database (`master_db`) stores organization metadata and admin user references in collections:
  - `organizations` - org metadata (name, collection name, admin user id, created_at)
  - `admins` - admin user credentials (email, hashed_password, org_collection, role, created_at)

- For each organization a dynamic collection is created with name pattern: `org_<organization_name>` inside a tenant database (or same DB).

## Authentication
- Admins authenticate via `/admin/login` which returns a JWT containing admin id and organization collection name.
- JWT used to secure endpoints like DELETE and update operations.

## Scalability & trade-offs
- **Pros:** Simple model, easy to implement, master DB tracks tenants. MongoDB collections are cheap to create.
- **Cons:** Large number of organizations => many collections can affect performance and management. Consider:
  - Using a single collection with `org_id` field (simpler, better indexing for many tenants).
  - Using separate databases per tenant for strict isolation (adds orchestration complexity).
- **Alternative design:** Use a shared-schema, tenant column design for multi-tenancy (scale friendly) or use separate DBs and a routing layer for stronger isolation.

