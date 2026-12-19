# Sistemos architektūra

Diagramų šaltiniai – `docs/diagrams/*.mmd`, PNG versijos darbui – `docs/figures/` (`make diagrams`).

## Komponentai

```mermaid
flowchart TB
    U([Naudotojas / naršyklė])

    subgraph WEB["Žiniatinklio sluoksnis"]
        V[toolkit/views.py<br/>vienas view visiems įrankiams]
        DV[datasets/views.py<br/>įkėlimas, istorija]
    end

    subgraph CORE["Karkaso branduolys (toolkit)"]
        REG[registry.py<br/>tool.yaml nuskaitymas]
        F[forms.py<br/>forma iš aprašo]
        T[tasks.py<br/>Job per django.tasks]
        R[runner.py<br/>python / command]
    end

    Y[(tools/*/tool.yaml)]
    DB[(SQLite: Dataset, Job,<br/>Structure + failai diske)]

    subgraph EXEC["Įrankiai"]
        P[Python funkcijos<br/>NW, profilis, analizė]
        C[Išorinės programos<br/>MAFFT, hmmbuild, hmmsearch]
        S[structures/services.py<br/>AlphaFold + sava DB]
    end

    subgraph EXT["Nuotoliniai servisai (REST)"]
        AF[[AlphaFold DB]]
        PE[[PDBe]]
        UP[[UniProt]]
    end

    U --> V & DV
    Y --> REG
    V --> REG & F & T
    T --> R
    R --> P & C & S
    T --> DB
    S --> DB
    DV --> DB
    S --> AF & PE
    DV --> UP
```

## Duomenų modelis

```mermaid
erDiagram
    JOB ||--o{ DATASET : "sukuria (outputs)"
    JOB }o--o{ DATASET : "naudoja (inputs)"
    STRUCTURE ||--o{ STRUCTURE_LOOKUP : "užklausos"

    JOB {
        string tool_id
        string tool_version
        json params
        json result
        string status
        datetime started
        datetime finished
    }
    DATASET {
        string name
        string format
        file file
        string source
        int n_records
    }
    STRUCTURE {
        string uniprot_id
        string entry_id
        float mean_plddt
        json experimental_pdb_ids
        file file
    }
    STRUCTURE_LOOKUP {
        string uniprot_id
        bool from_cache
        datetime created
    }
```

## Įrankio vykdymas

```mermaid
sequenceDiagram
    actor N as Naudotojas
    participant V as tool_run view
    participant F as ToolForm
    participant T as run_job (django.tasks)
    participant R as runner.execute
    participant D as Dataset / Job

    N->>V: GET /tools/mafft/
    V->>F: forma iš tool.yaml
    V-->>N: forma
    N->>V: POST (parametrai)
    V->>F: is_valid() – tipai, abėcėlė, formatai
    V->>D: Job(status=queued)
    V->>T: enqueue(job.id)
    T->>R: execute(tool, params, workdir)
    R-->>T: rezultatai (reikšmės + failai)
    T->>D: nauji Dataset, Job(status=done)
    V-->>N: redirect /tools/jobs/<id>/
```

## Struktūros gavimas (sava DB + AlphaFold DB)

```mermaid
flowchart TD
    A[UniProt numeris] --> B{Yra savoje DB?}
    B -- taip --> C[Grąžinti iš DB<br/>StructureLookup from_cache=true]
    B -- ne --> D[AlphaFold DB API<br/>/api/prediction/ID]
    D -->|404| E[Klaida: struktūros nėra]
    D --> F[Atsisiųsti PDB failą]
    F --> G[Vidutinis pLDDT<br/>iš B-faktoriaus]
    G --> H[PDBe: eksperimentinės<br/>struktūros]
    H --> I[Išsaugoti Structure<br/>from_cache=false]
    C --> J[3D peržiūra 3Dmol.js]
    I --> J
```

## Analizės grandinė

```mermaid
flowchart LR
    A[(FASTA<br/>įkėlimas / UniProt)] -->|fasta| M[MAFFT]
    M -->|alignment| P[Lygiavimo profilis]
    M -->|alignment| HB[hmmbuild]
    HB -->|hmm| HS[hmmsearch]
    A2[(Kitas FASTA<br/>rinkinys)] -->|fasta| HS
    HS -->|hmmer_tblout| RES[Rasti homologai]
    RES -.UniProt ID.-> AF[AlphaFold DB<br/>struktūra]
```
