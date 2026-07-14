# 🗺️ EthnoGen Nexus: Document Dependency Map

This map describes the upstream and downstream dependencies between all documentation and research files in the reorganized repository.

---

## 🔗 Dependency Index

| Document Path | Upstream Dependencies (What it relies on) | Downstream Dependencies (What relies on it) |
| :--- | :--- | :--- |
| **[SRS](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md)** | None (Root Specifications) | [PROJECT_ARCHITECTURE](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md) |
| **[PROJECT_ARCHITECTURE](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md)** | [SRS](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md) | [validation_plan](file:///D:/Ethnogen_V2/docs/validation/validation_plan.md) |
| **[validation_plan](file:///D:/Ethnogen_V2/docs/validation/validation_plan.md)** | [PROJECT_ARCHITECTURE](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md) | [validation_report](file:///D:/Ethnogen_V2/docs/validation/validation_report.md) |
| **[validation_report](file:///D:/Ethnogen_V2/docs/validation/validation_report.md)** | [validation_plan](file:///D:/Ethnogen_V2/docs/validation/validation_plan.md) | [results](file:///D:/Ethnogen_V2/docs/validation/results.md) |
| **[results](file:///D:/Ethnogen_V2/docs/validation/results.md)** | [validation_report](file:///D:/Ethnogen_V2/docs/validation/validation_report.md) | [red_team_pipeline_audit](file:///D:/Ethnogen_V2/docs/audits/red_team_pipeline_audit.md) |
| **[red_team_pipeline_audit](file:///D:/Ethnogen_V2/docs/audits/red_team_pipeline_audit.md)** | [results](file:///D:/Ethnogen_V2/docs/validation/results.md), [TRAINING_REPORT](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md) | [SESSION_2_VERIFICATION_REPORT](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md) |
| **[TRAINING_REPORT](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md)** | [validation_plan](file:///D:/Ethnogen_V2/docs/validation/validation_plan.md) | [V2_REBUILD_PROOFS](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md), [03_Technical_Report](file:///D:/Ethnogen_V2/docs/hackathon/03_Technical_Report.md) |
| **[SESSION_2_VERIFICATION_REPORT](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md)** | [red_team_pipeline_audit](file:///D:/Ethnogen_V2/docs/audits/red_team_pipeline_audit.md) | [V2_REBUILD_PROOFS](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md), [05_Project_Fact_Sheet](file:///D:/Ethnogen_V2/docs/hackathon/05_Project_Fact_Sheet.md) |
| **[V2_REBUILD_PROOFS](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md)** | [SESSION_2_VERIFICATION_REPORT](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md), [TRAINING_REPORT](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md) | [03_Technical_Report](file:///D:/Ethnogen_V2/docs/hackathon/03_Technical_Report.md) |
| **[Hackathon Deck](file:///D:/Ethnogen_V2/docs/hackathon/)** | [V2_REBUILD_PROOFS](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md), [TRAINING_REPORT](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md) | None (Final Pitch Output) |

---

## 🎨 Visual Dependency Flow

```mermaid
graph TD
    classDef srs fill:#9b59b6,stroke:#8e44ad,stroke-width:2px,color:#fff;
    classDef arch fill:#f1c40f,stroke:#f39c12,stroke-width:2px,color:#000;
    classDef val fill:#2ecc71,stroke:#27ae60,stroke-width:2px,color:#fff;
    classDef audit fill:#e67e22,stroke:#d35400,stroke-width:2px,color:#fff;
    classDef history fill:#3498db,stroke:#2980b9,stroke-width:2px,color:#fff;
    classDef pitch fill:#e74c3c,stroke:#c0392b,stroke-width:2px,color:#fff;

    %% Nodes
    SRS["docs/srs/EthnoGen_Nexus_SRS_v2_1.md"]:::srs
    LEDGER["docs/srs/project_ledger.md"]:::srs
    
    ARCH["docs/architecture/PROJECT_ARCHITECTURE.md"]:::arch
    
    VPLAN["docs/validation/validation_plan.md"]:::val
    VREP["docs/validation/validation_report.md"]:::val
    VRES["docs/validation/results.md"]:::val
    
    RAUDIT["docs/audits/red_team_pipeline_audit.md"]:::audit
    DOC_AUDIT["docs/audits/documentation_audit_report.md"]:::audit
    
    TREP["docs/history/TRAINING_REPORT.md"]:::history
    S2VER["docs/history/SESSION_2_VERIFICATION_REPORT.md"]:::history
    PROOFS["docs/history/V2_REBUILD_PROOFS.md"]:::history
    MIG_LOG["docs/history/migration_log.md"]:::history
    
    PITCH["docs/hackathon/ (01_Exec_Summary to 09_Appendix)"]:::pitch

    %% Edges
    SRS --> LEDGER
    SRS --> ARCH
    
    ARCH --> VPLAN
    
    VPLAN --> VREP
    VREP --> VRES
    VPLAN --> TREP
    
    VRES --> RAUDIT
    TREP --> RAUDIT
    
    RAUDIT --> S2VER
    
    S2VER --> PROOFS
    TREP --> PROOFS
    DOC_AUDIT --> MIG_LOG
    
    PROOFS --> PITCH
    TREP --> PITCH
```

---
*For folder directory navigation, see [INDEX.md](file:///D:/Ethnogen_V2/INDEX.md).*
