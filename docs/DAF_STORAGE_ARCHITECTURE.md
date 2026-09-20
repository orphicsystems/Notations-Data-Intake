# Storage architecture reference

The implemented storage consists of content-addressed artifact bytes and a local SQLite metadata index. The index supports lookup; it does not redefine evidence identities or acquisition semantics.

[Indexed durable storage](DAF_INDEXED_STORAGE.md) documents the blob layout, metadata queries, existing-directory compatibility, validation and limitations. [Durable storage](DAF_DURABLE_STORAGE.md) documents the evidence persistence boundary.

No external object-storage or database service is required by this interface.
