# Connection design and sync validation

This page describes how to design an Airbyte connection so that a sync can be
checked, repeated, and debugged without guessing. It complements the offline
source-definition pattern in this repository. That pattern runs with bundled
fixture data and the Python standard library. A live Airbyte installation,
connector run, and destination load are not validated by this repository, so
treat every live step below as a procedure to prove in your own environment,
with the Airbyte and connector versions you actually deploy recorded first.

## Start from the contract, not the connector catalogue

Before choosing a source connector, write down the contract the destination
must satisfy: which entities are needed, which fields are required, what the
primary key of each stream is, how deletes should be represented, and how
fresh the data must be. Airbyte sources expose streams, and each stream has a
schema, supported sync modes, and usually a cursor field for incremental
replication. If the contract needs history, a full-refresh overwrite that
keeps only the latest snapshot will silently destroy it. If the contract
needs current state only, append-only replication will grow without bound and
force every downstream query to deduplicate. Deciding this first prevents the
common failure of accepting connector defaults that do not match the use.

Record, for each stream, the chosen sync mode, the cursor field if any, and
the destination table or namespace. Full refresh with overwrite is simple and
self-healing, but it re-reads everything and can be expensive or rate limited
at the source. Incremental append reads only records newer than the cursor,
which is cheaper, but it depends on the cursor being monotonic and reliably
populated; a source that backfills old timestamps will be missed. Incremental
deduplication keeps one row per primary key, which suits current-state tables,
but it requires a trustworthy primary key and it hides intermediate changes.

## Configuration discipline

Keep connection configuration in version control as a reviewed description,
and keep credentials out of that description entirely. Source and destination
secrets belong in the deployment's secret store or environment, injected at
run time, never committed beside the connection definition. Name connections
by source, destination, and purpose rather than by person, so logs remain
readable after staff change. Pin connector versions where the deployment
allows it, and treat a connector upgrade as a change that needs a test sync:
connector releases can rename fields, change types, or alter cursor behavior,
and an unpinned upgrade can change a working pipeline overnight.

Separate environments. A development connection should point at a disposable
destination schema or database, use read-only source credentials scoped to
the minimum tables or API scopes, and run against the smallest data volume
that still exercises pagination, nulls, and time-zone handling. Production
credentials should not be usable from a laptop experiment, and a test sync
should never be able to overwrite a production table because a namespace was
left at its default.

## Validation that catches real failures

A green sync status only means the job finished. Validate the result:

1. **Row counts and freshness.** Compare destination counts with a source
   count or a known control total, and check the maximum cursor value landed.
   A sync that lands zero rows after a schema change is a failure even if the
   job reports success.
2. **Schema drift.** Diff the landed columns and types against the contract.
   New columns may be harmless; a renamed or retyped column breaks downstream
   models and should stop promotion until reviewed.
3. **Key integrity.** Check for duplicate primary keys in deduplicated
   streams and for null keys anywhere. Duplicates usually mean the cursor or
   key choice is wrong, not that the destination needs a manual cleanup.
4. **Type and time handling.** Inspect timestamps for time-zone shifts,
   decimals for float rounding, and nested JSON for fields flattened or
   stringified differently than expected. Geospatial payloads deserve a
   specific check: confirm coordinate order, precision, and whether geometry
   arrived as text, JSON, or a native spatial type.
5. **Delete behavior.** If the source deletes records, confirm how that is
   represented. Many connectors do not propagate hard deletes in incremental
   modes, so a destination can retain rows the source removed. If that
   matters, schedule periodic full-refresh reconciliation or a key-set
   comparison instead of assuming deletes flow through.

Run these checks as queries or scripts that return pass or fail, and keep the
results with the sync log. Manual spot checks in a user interface do not
scale and cannot be audited later.

## Failure modes and recovery

The frequent failures are mundane. Expired or under-scoped credentials fail
at connection test or part-way through a long sync. Source rate limits turn a
full refresh into a multi-hour job or a partial load. A cursor field that is
updated in place without changing value order can skip records. Destination
storage fills when append modes retain every version. Schema changes at the
source can make a previously valid stream fail discovery.

Recovery depends on state. Airbyte tracks sync state, including cursor
positions, so resetting a connection or clearing state forces a fuller
re-read; do that deliberately, in the development environment first, and note
the expected destination effect before doing it anywhere that matters. Prefer
re-running a failed sync over hand-editing destination rows: hand edits are
invisible to the next sync and to anyone debugging later. If a partial load
landed, decide whether the destination mode makes a re-run idempotent. Append
modes can duplicate rows on re-run if keys are not deduplicated downstream,
so the validation queries above should run after every recovery, not only
after scheduled syncs.

## Operations and security notes

Alert on absence, not only on failure: a connection that stops being
scheduled produces no error at all. Track sync duration and rows landed over
time; a gradual duration increase often announces source growth or a cursor
that stopped filtering. Restrict who can edit connections and view logs,
because logs can contain record samples and configuration detail. Rotate
source credentials on the same schedule as other service credentials, and
test the rotation on the development connection first. Finally, document the
owner, purpose, and downstream consumers of each connection. An undocumented
connection that nobody dares to turn off is an operational liability, and the
cheapest time to write that note is when the connection is created.
