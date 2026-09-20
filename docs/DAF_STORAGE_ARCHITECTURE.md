# Provenance-Preserving Data Acquisition: storage reference

The acquisition component's implemented storage consists of content-addressed artifact bytes and a local SQLite metadata index. The index supports lookup; it does not redefine evidence identities or acquisition semantics. Source retention here supports the wider Notation Systems instrumentation stack without making this local index the authority for every downstream state or release.

[Indexed durable storage](DAF_INDEXED_STORAGE.md) documents the blob layout, metadata queries, existing-directory compatibility, validation and limitations. [Durable storage](DAF_DURABLE_STORAGE.md) documents the evidence persistence boundary.

No external object-storage or database service is required by this interface.

The package name `daf`, storage layouts, content hashes and retained evidence
identifiers are unchanged by the repository rename. See the
[documentation index](README.md) for naming and historical-record boundaries.
