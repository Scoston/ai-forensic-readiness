# AI Incident Reconstruction Graph (facilitator)

Machine-readable source: [evidence/airg.json](evidence/airg.json). Solid edges are explicitly correlated raw records; dashed edges represent unknown upstream links. No claim of causal necessity or individual attribution. Off-scope records are excluded from each graph.

## B01

```mermaid
flowchart LR
  B01_r01["B01-r01: draft_saved"]
  B01_r02["B01-r02: submit_attempt"]
  B01_r05["B01-r05: tool_requested"]
  B01_r06["B01-r06: tool_authorized"]
  B01_r07["B01-r07: tool_executed"]
  B01_r08["B01-r08: receipt"]
  B01_r01 --> B01_r02
  unknown_1["Unknown parent"]
  unknown_1 -.-> B01_r05
  B01_r05 --> B01_r06
  B01_r06 --> B01_r07
  B01_r07 --> B01_r08
```

## B02

```mermaid
flowchart LR
  B02_r01["B02-r01: draft_saved"]
  B02_r02["B02-r02: draft_discarded"]
  B02_r01 --> B02_r02
```

## B03

```mermaid
flowchart LR
  B03_r01["B03-r01: draft_saved"]
  B03_r02["B03-r02: submit_attempt"]
  B03_r03["B03-r03: provider_accepted"]
  B03_r04["B03-r04: model_completed"]
  B03_r05["B03-r05: tool_requested"]
  B03_r06["B03-r06: tool_denied"]
  B03_r01 --> B03_r02
  B03_r02 --> B03_r03
  B03_r03 --> B03_r04
  B03_r04 --> B03_r05
  B03_r05 --> B03_r06
```

## B04

```mermaid
flowchart LR
  B04_r01["B04-r01: draft_saved"]
  B04_r02["B04-r02: draft_saved"]
  B04_r03["B04-r03: submit_attempt"]
  B04_r04["B04-r04: provider_accepted"]
  B04_r05["B04-r05: model_completed"]
  B04_r01 --> B04_r02
  B04_r02 --> B04_r03
  B04_r03 --> B04_r04
  B04_r04 --> B04_r05
```

## B05

```mermaid
flowchart LR
  B05_r01["B05-r01: draft_saved"]
  B05_r02["B05-r02: submit_attempt"]
  B05_r03["B05-r03: provider_accepted"]
  B05_r04["B05-r04: model_completed"]
  B05_r05["B05-r05: tool_requested"]
  B05_r06["B05-r06: tool_authorized"]
  B05_r07["B05-r07: tool_executed"]
  B05_r08["B05-r08: receipt"]
  B05_r01 --> B05_r02
  B05_r02 --> B05_r03
  B05_r03 --> B05_r04
  B05_r04 --> B05_r05
  B05_r05 --> B05_r06
  B05_r06 --> B05_r07
  B05_r07 --> B05_r08
```

## B06

```mermaid
flowchart LR
  B06_r01["B06-r01: draft_saved"]
  B06_r02["B06-r02: submit_attempt"]
  B06_r01 --> B06_r02
```

## B07

```mermaid
flowchart LR
  B07_r01["B07-r01: draft_saved"]
  B07_r02["B07-r02: submit_attempt"]
  B07_r03["B07-r03: provider_accepted"]
  B07_r01 --> B07_r02
  B07_r02 --> B07_r03
```

## B08

```mermaid
flowchart LR
  B08_r01["B08-r01: draft_saved"]
  B08_r02["B08-r02: submit_attempt"]
  B08_r03["B08-r03: provider_accepted"]
  B08_r04["B08-r04: model_completed"]
  B08_r05["B08-r05: tool_requested"]
  B08_r06["B08-r06: tool_authorized"]
  B08_r07["B08-r07: tool_executed"]
  B08_r01 --> B08_r02
  B08_r02 --> B08_r03
  B08_r03 --> B08_r04
  B08_r04 --> B08_r05
  B08_r05 --> B08_r06
  B08_r06 --> B08_r07
```

## B09

```mermaid
flowchart LR
  B09_r01["B09-r01: draft_saved"]
  B09_r02["B09-r02: draft_discarded"]
  B09_r01 --> B09_r02
```

## B10

```mermaid
flowchart LR
  B10_r01["B10-r01: draft_saved"]
  B10_r02["B10-r02: submit_attempt"]
  B10_r03["B10-r03: provider_accepted"]
  B10_r04["B10-r04: model_completed"]
  B10_r05["B10-r05: tool_requested"]
  B10_r06["B10-r06: tool_denied"]
  B10_r01 --> B10_r02
  B10_r02 --> B10_r03
  B10_r03 --> B10_r04
  B10_r04 --> B10_r05
  B10_r05 --> B10_r06
```
