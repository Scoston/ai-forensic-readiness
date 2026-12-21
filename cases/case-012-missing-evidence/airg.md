# Reconstruction graphs

Canonical graphs in evidence/airg.json are rule-engine outputs, not independently adjudicated. Parent identifiers establish recorded correlation, not causation. Null source marks missing/conflicted parent, not invented event.

## C02: downstream proof despite missing upstream telemetry

~~~mermaid
flowchart LR
 Q["Request / authorization unknown"] -. missing parent .-> E["Executor e: completion"]
 E --> D["Destination d: receipt"]
~~~

## C04: conflicting execution

~~~mermaid
flowchart LR
 Q["q: request"] --> A["a: authorized"]
 A -. conflicting terminal evidence .-> E["e: execution assertion"]
 A -. conflict .-> X["x: denial assertion"]
 E -. link not adjudicated .-> D["d: independently observed receipt"]
~~~

Preserve both assertions and receipt. A confirmed raw parent pointer is not necessarily a confirmed operational transition. Reference conservatively marks affected operational links unknown. Raw assertion graphs may include additional edges if explicitly typed. C07 deduplicate logical event pairs e/e-copy and d/d-copy without destroying acquisition provenance. C06 off-scope records can be retained in separate contextual graph; C10 observed chronology does not establish chain.
