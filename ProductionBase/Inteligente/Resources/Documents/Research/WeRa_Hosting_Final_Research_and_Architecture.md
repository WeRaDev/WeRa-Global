# WeRa Hosting
## Final research brief, architecture decision and implementation-agent handoff

Version: 2.0 — incorporates the critical review  
Date: 13 November 2026  
Document status: Final research deliverable; conditional architecture recommendation  
Authorization status: No infrastructure changes authorized by this document  
Supersedes: The previous WeRa Hosting architecture recommendation

## 1. Decision summary

Recommend independently deployed client Odoo environments, coordinated through a provider management plane. Do not use a shared multi-company database as the default boundary between unrelated hosting clients.

Select a federated management model: a provider-owned Odoo environment handles commercial and service records; a separately secured infrastructure-management interface handles fleet operations. A common provider entry page connects the two. Integrate status and approved actions progressively instead of initially building a custom all-in-one hosting platform.

This is a selected logical architecture, not a verified combination of software products. The exact infrastructure tooling, identity provider and backup tooling remain discovery-dependent. They must be selected before implementation approval, using the gates in this document.

Recommended baseline:

- Separate application database, Odoo runtime, filestore, configuration, secrets and release per client.
- Container-based client isolation as a provisional deployment mechanism, with VMs available where requirements justify them.
- Per-client PostgreSQL service as a provisional maintenance-independence preference, not a mandatory consequence of database separation. Compare its actual overhead against a shared cluster after discovery.
- Initial placement on Frank only if resource and recovery validation succeeds.
- The same logical client unit can run on other machines without merging client data.
- Central identity for provider staff is a target capability, subject to compatibility and lifecycle testing. Separate client application sessions remain normal.

Odoo's production guidance explicitly recommends customer data/file isolation using containers or appropriate jail techniques. It does not prescribe this entire management architecture or require a PostgreSQL service per client. Those are design judgments, identified separately below. [web:3]

### 1.1 What is complete and what is not

Complete: requirements consolidation; Odoo capability review; layered architecture comparison; preferred logical management approach; access and recovery requirements; diagrams; evidence mapping; and implementation-agent validation contract.

Not complete: current-state audit; product selection; hardware sizing; price calculation; tested identity/fleet integrations; migration design; production configuration; or implementation. These were either explicitly deferred by the owner or require the deferred evidence.

The deliverable is final for the research phase. It is not a claim that the platform is ready to deploy.

## 2. Consolidated project narrative

This is an edited narrative based on the original recording and the owner's confirmed clarifications, not a verbatim transcript.

Inteligente is a consultancy, research and development company with two pillars. Human Center helps people understand and apply innovation; Automation Surface helps organizations adopt AI automation for processes, workflows and tasks.

Clients also request website development. Fonseca Gardens and InvisibleCity websites are hosted on Frank, the provider's own machine. Relevant domains are inteligente.site, FonsecaGardens.pt and INVISIBLECITY.SITE. InvisibleCity is also called InCity.

Under WeRa Global, WeRa Hosting covers both immediate internal restructuring and the foundation for a future managed hosting service. Each client must sign in through its own website, edit content, manage leads and bookings, and use its own business applications. Clients must not see or edit each other's private information.

Separate client environments are preferred so that routine work on one client does not interrupt another. Backups, restores, upgrades and moves must be independently manageable. Provider staff need centralized oversight, login coordination, client-service and billing records, Odoo access and infrastructure controls. Contributors must be assigned to specific environments.

Clients may request migration to Odoo Online or third-party hosting. Destination compatibility and preservation of functionality must be assessed rather than guaranteed indiscriminately.

SolarCity (City of Light) owns agent permissions and operating policies. WeRa Hosting must accommodate that integration without inventing a parallel governance model.

Filantropiasolar runs on another machine. Further machines may later host more client environments. The desired result is a simple, evidence-based operating architecture with controlled security risks, complexity and bottlenecks.

This task stops at research and a Markdown recommendation suitable for the future implementation agent. Infrastructure details and supporting evidence will be provided afterward.

## 3. Project baseline and scope

### 3.1 Confirmed entities

| Entity | Confirmed identifier | Role |
|---|---|---|
| Consultancy / R&D | Inteligente | Develops solutions |
| Company website | inteligente.site | Provider-owned workload; hosting location unverified |
| Business pillars | Human Center; Automation Surface | Service context |
| Umbrella | WeRa Global | Organizational context |
| Hosting project | WeRa Hosting | Internal restructuring and future service |
| Existing machine | Frank | Hosts the two described client websites |
| Client | Fonseca Gardens / FonsecaGardens.pt | Independent client boundary |
| Client | InvisibleCity / InCity / INVISIBLECITY.SITE | Independent client boundary |
| Agent framework | SolarCity (City of Light) | External integration/policy authority |
| Other project | Filantropiasolar | Runs on another machine; exact domain unknown |

The future hosting company's legal structure is outside scope.

### 3.2 Requirement register

| ID | Requirement | Acceptance evidence |
|---|---|---|
| R01 | Clients cannot access each other's private information | Cross-tenant application, file, database and network tests |
| R02 | Routine client application maintenance is independent | Change/restart A without restarting or modifying B |
| R03 | Backups and restores are per client | Restore A into isolation; verify completeness and B unchanged |
| R04 | Upgrade and migration are per client | Rehearsal with pinned versions and controlled cutover |
| R05 | Provider has central oversight and operational entry points | Inventory, status, commercial records, actions and assignments linked by tenant ID |
| R06 | Client operators edit websites and use business applications | Role-based workflow tests for content, leads and bookings |
| R07 | Staff and contractors have assigned access | Provisioning, expiry and revocation tests |
| R08 | Fleet supports multiple machines | Inventory/operations model not tied to one host |
| R09 | Exit requests are supported | Destination assessment, tested transfer and signed acceptance |
| R10 | SolarCity integration respects its policy | Approved integration contract and tenant-scoped tests |
| R11 | Complexity remains controlled | Minimum operating model and named component ownership |
| R12 | Evidence is independently retrievable | Portable documentation metadata in section 14 |

### 3.3 Scope boundaries

Included: the above requirements, architecture choices, official Odoo findings, operational acceptance requirements and next-stage decision gates.

Excluded: live server inspection; state-changing connector actions; deployments; backup execution; migrations; changes to SolarCity; legal conclusions; numeric SLA promises; and invented infrastructure values.

Client counts, growth, traffic, concurrent users, storage growth, budget, recovery-point objective (RPO), recovery-time objective (RTO), maintenance windows and location obligations remain unknown. The owner's earlier capacity answer did not supply numeric values. No sizing or cost claim is made.

## 4. Evidence and interpretation rules

Each material platform finding below points to a portable source ID in section 14. Source IDs E01–E09 are local document identifiers, not conversation citation tokens. Official source locations and relevant sections are supplied so another agent can retrieve them independently.

Labels:

- Requirement: supplied by the owner or derived as an acceptance condition for the agreed service.
- Fact: directly supported by official documentation, with a source ID.
- Decision: a proposed architecture choice, not a vendor claim.
- Conditional: subject to later discovery or owner approval.

Odoo 19.0 is the research baseline, not an assertion about deployed software, the latest release, or an instruction to upgrade. Before implementing, verify all findings against the actual installed and proposed target versions and editions.

### 4.1 Key verified findings

| Finding | Source | Architectural consequence |
|---|---|---|
| Multi-company uses one database; some data is shared; new products and contacts are shared by default unless restricted | E02 | Do not use it as the unrelated-client lifecycle boundary |
| One Odoo runtime can serve multiple databases; database filtering and public manager restrictions are required production concerns | E01 | Database routing is not application-runtime isolation |
| Odoo recommends isolating customer files/data and protecting remote database/filestore backups | E01 | Isolate tenants and make recovery a first-class service |
| Internal users have configurable application rights; portal users have restricted preset access | E08 | Do not assume portal users can administer client business apps |
| Odoo Online rejects non-standard apps and checks transfer compatibility | E03 | Online exit requires a compatibility assessment |
| Uninstalling apps deletes associated records and can uninstall dependencies | E04 | Never treat module removal as a harmless portability step |
| Enterprise registration guidance permits one linked database per subscription and handles test copies separately | E05 | Validate commercial coverage per live database |
| Google OAuth sign-in is documented, but that is not cross-database provisioning | E06 | Identity and authorization lifecycle need separate testing |
| JSON-2 is new in 19.0, uses normal access controls, recommends bot users and gives each call its own transaction | E07 | Version-aware, tenant-scoped agent integration |
| Upgrades require compatible custom modules and thorough testing | E09 | Per-client rehearsal and compatible recovery release |

These findings are supported by the official pages retrieved for this revision. [web:3][web:18][web:21][web:17][web:42][web:38][web:24][web:39][web:4]

## 5. Layered architecture decisions

The earlier flat comparison mixed tenancy, isolation and placement. This revision evaluates them separately. Scores are qualitative design judgments, not benchmarks.

### 5.1 Data tenancy

| Option | Benefit | Cost / conflict | Outcome |
|---|---|---|---|
| Shared database, company/website separation | Convenient native cross-company interface | Shared restore/upgrade lifecycle; data extraction needed to move one client | Reject for unrelated clients |
| Separate client databases | Clear recovery/export boundary | Requires cross-environment management | Select |

Reasoning: multi-company can restrict access, but it remains one database and includes shared-record behavior (E02). The rejection is based on lifecycle requirements, not a claim that multi-company permissions cannot work.

### 5.2 Odoo application runtime

| Option | Benefit | Cost / conflict | Outcome |
|---|---|---|---|
| Shared runtime with multiple databases | Less service overhead | Shared process/code/dependency maintenance | Not preferred |
| Separate runtime per client | Independent releases, dependencies and restart scope | More instances to operate | Select |

Odoo supports shared-runtime multi-database hosting (E01). Separate runtimes are selected to meet R02/R04, not because shared runtimes are unsupported.

### 5.3 PostgreSQL engine lifecycle

| Option | Benefit | Limitation | Decision |
|---|---|---|---|
| Shared cluster; separate DBs/roles | Lower instance-management overhead | Shared engine maintenance, restart and failure domain | Permitted alternative after validation |
| Per-client service/cluster | DB-engine maintenance matches client boundary | More memory, backup and engine instances | Provisional preference |

Per-client PostgreSQL is not mandatory for independent Odoo upgrades. It becomes valuable when independent PostgreSQL engine maintenance is required. Measure real overhead and confirm desired maintenance scope before selecting.

If using a shared cluster, demonstrate role isolation, deny cross-client connections, document engine maintenance affecting all tenants, and obtain owner acceptance. If the owner rejects that coupling, use per-client services or stronger isolation.

### 5.4 Isolation mechanism

| Option | Fit | Condition |
|---|---|---|
| Separate host processes/directories | Could reduce tooling change | Must prove equivalent isolation and maintainability; not preferred default |
| Containers | Preferred logical starting point | Verify deployment/runtime security, volume/network boundaries and supportability |
| Per-client VMs | Stronger guest-OS boundary | Select for justified trust or contractual requirements; assess overhead |

Odoo recommends customer isolation via containers or appropriate jail techniques (E01), but no particular container product or configuration is certified by this report. Containers share host dependencies; VMs also depend on a hypervisor/physical host. Neither is a zero-interruption guarantee.

### 5.5 Placement

Single-host and multi-host deployment are placements of the same logical units, not competing tenancy architectures. Frank is a candidate, not a validated destination. Prefer one independently deployable client unit that can move between approved hosts.

Do not introduce a distributed scheduler merely because a second machine exists. Discover current tooling first. Adopt more orchestration only when documented operational needs justify it.

## 6. Central management: selected approach

### 6.1 Alternatives

| Approach | Advantages | Risks | Outcome |
|---|---|---|---|
| Provider Odoo as both business system and host-control application | One familiar interface | Privileged integrations/custom code can enlarge the impact of a business-app compromise | Do not select as the initial control model |
| Provider Odoo plus separate infrastructure interface, joined through a common entry point | Clear authority split; reuse existing tools; incremental integration | More than one underlying interface; identity/status integration must be tested | Select |
| Bespoke unified hosting portal | Tailored workflows and appearance | Custom product, security, connector and maintenance burden | Defer unless a measured need justifies it |

This is a logical selection based on the requested simplicity and separation of authority. It is not a completed vendor evaluation. Actual products are selected after discovery; choosing them without evidence could duplicate tools already in use or introduce incompatible dependencies.

### 6.2 Ownership and systems of record

| Capability | Authoritative owner/system | Boundary |
|---|---|---|
| Client relationship, contracts, service requests, invoices | Provider-owned Odoo, using verified available apps | Provider commercial records only |
| Environment inventory and desired release state | Version-controlled deployment/inventory records | Technical source of truth; no secret values |
| Fleet operations and execution result | Separate authenticated infrastructure tooling | Named, scoped operational identities |
| Human identity | Selected compatible identity service | Authentication, not automatic tenant authorization |
| Per-client app permissions | Each client's Odoo database | Groups/rules and explicit account lifecycle |
| Credentials | Selected secrets mechanism | Store references elsewhere, not values |
| Backup retention and recovery evidence | Backup system and recovery register | Separate archive-deletion authority |
| Monitoring/alerts | Selected operational monitoring | Provider on-call/response ownership |
| Agent authority | SolarCity | Hosting enforces target and credential boundaries |

A common immutable tenant ID joins these records. Hostname, company display name and database name are attributes, not interchangeable identity keys.

Do not assume CRM, subscription billing, helpdesk or automation features are installed or included in the current edition. Map required workflows to verified capabilities and contracts before configuration. Record a manual process where an unavailable app would otherwise create an unstated dependency.

### 6.3 Meaning of unified access

The common entry point displays clients and authorized actions, with links into relevant applications. Compatible single sign-on should reduce repeated authentication for staff, but it does not merge Odoo sessions or databases.

Google sign-in establishes an official OAuth integration example (E06). It does not prove generic identity-provider compatibility, automatic user synchronization, or immediate revocation of existing sessions/API keys. Test those separately. Preserve controlled local recovery access. Odoo.com database-owner accounts carry additional OAuth warnings (E06).

Do not put universal host credentials in the provider Odoo application. Any integrated action must use a scoped execution path, target validation and an auditable result.

### 6.4 Minimum operating model and complexity limits

| Stage | Required capability | Completion meaning |
|---|---|---|
| Initial safe operation | Tenant inventory, named access, client-specific releases, remote backups, restore evidence, alerts, documented change process, provider service records | Safe managed operation; centralized overview, not full automation |
| Before calling management fully unified | Staff sign-in/lifecycle tested; status joins by tenant ID; approved operations launched/tracked centrally; billing/service ownership verified | R05/R07 satisfied end to end |
| Before substantial fleet growth | Repeatable provisioning, tested offboarding, capacity forecasting, reduced manual drift | Growth does not depend on undocumented procedures |
| Optional later | Bespoke UI, self-service operations, distributed scheduling, richer billing automation | Separate business case and authorization |

No new custom portal, general-purpose privileged agent gateway, distributed orchestrator or event bus is required by the initial recommendation. Reuse safe existing capabilities first. Any new persistent component needs an owner, documented recovery method and justification.

Manual steps are allowed if named, recorded and tested. They are not to be mislabeled as automated integration.

## 7. Architecture diagrams

All diagrams show proposed logical boundaries, not inspected infrastructure.

### 7.1 Management and service flow

```mermaid
flowchart TB
    Staff[Named provider staff and contractors] --> Entry[Common authenticated entry point]
    Entry --> Business[Provider Odoo - service and commercial records]
    Entry --> Fleet[Separate infrastructure management interface]
    Inventory[Versioned tenant inventory and release state] --> Fleet
    Fleet -->|Approved scoped actions| A[Client A stack]
    Fleet -->|Approved scoped actions| B[Client B stack]
    Monitor[Monitoring and backup status] --> Entry
    Identity[Compatible identity service] --> Entry
    Identity -->|Tested sign-in integration| A
    Identity -->|Tested sign-in integration| B
    Solar[SolarCity policy authority] --> Scoped[Tenant-scoped integration identity]
    Scoped --> A
    Scoped --> B
    Users[Client users and public visitors] --> Ingress[Domain-aware HTTPS ingress]
    Ingress --> A
    Ingress --> B
```

### 7.2 Placement

```mermaid
flowchart TB
    Management[Private authorized management access] --> Frank
    Management --> Other
    Management --> Future
    subgraph Frank[Frank - candidate placement pending discovery]
      Proxy[HTTPS ingress]
      subgraph Gardens[Fonseca Gardens boundary]
        O1[Odoo runtime] --> D1[Client database]
        O1 --> F1[Private filestore]
      end
      subgraph InCity[InvisibleCity boundary]
        O2[Odoo runtime] --> D2[Client database]
        O2 --> F2[Private filestore]
      end
      Proxy --> O1
      Proxy --> O2
    end
    subgraph Other[Existing other machine]
      FS[Filantropiasolar - actual layout unverified]
    end
    subgraph Future[Future approved host]
      N[Additional independent client units]
    end
```

Database boxes do not mandate separate PostgreSQL engines; section 5.3 governs that decision. The host of inteligente.site remains unknown. Do not relocate workloads simply to match the diagram.

### 7.3 Trust and recovery boundaries

```mermaid
flowchart LR
    Public[Public internet] --> HTTPS[Controlled HTTPS ingress]
    HTTPS --> A[Tenant A application boundary]
    HTTPS --> B[Tenant B application boundary]
    Provider[Provider privileged operations boundary] -->|Explicit authorized access| A
    Provider -->|Explicit authorized access| B
    Solar[SolarCity - separate scoped identities] --> A
    Solar --> B
    A --> DA[Private DB and files A]
    B --> DB[Private DB and files B]
    Recovery[Protected recovery controller] -->|Approved capture path| DA
    Recovery -->|Approved capture path| DB
    Recovery --> Archive[Retained archive - separate deletion authority]
```

No tenant-to-tenant access is intended. Backup arrows represent a selected later capture workflow, not unrestricted database access. A compromised public application must not inherit the management network's general authority.

## 8. Security and access contract

### 8.1 Access matrix

| Principal | Application access | Infrastructure | Backup/export |
|---|---|---|---|
| Public visitor | Published public features only | None | None |
| Client operator | Assigned own-client website/apps | None by default | Authorized request |
| Client external customer | Configured own-client portal scope | None | Own permitted records only |
| Designer | Assigned website rights | None by default | None |
| Developer | Assigned staging; approved production scope | Only separately approved task scope | No retained-archive administration |
| Provider administrator | Named, explicitly authorized environments | Separate elevated role | Approved recovery role |
| Backup identity | Necessary capture/read scope | Minimum required | No unrestricted archive deletion |
| SolarCity agent | Approved per-client business actions | Not assumed | Not assumed |

Internal, portal and public users are distinct in Odoo. Portal access cannot be assumed to provide the backend rights requested here (E08).

### 8.2 Deployment requirements

Apply version-appropriate Odoo production controls (E01): HTTPS; controlled proxy trust and websocket routing; explicit intended database selection; disabled public database listing/manager; non-superuser application DB access; restricted database ownership; resource limits; updates and restricted management access.

Additional design requirements:

- No public PostgreSQL, secrets or container-management endpoints.
- No shared writable client filestore or live code directories.
- Unknown hostnames fail closed rather than serving another tenant.
- Test Host, forwarded-header and API database-target manipulation.
- Client application containers do not receive host container-runtime control.
- Public workloads cannot traverse the private management network except for explicitly necessary services.
- Application/host privileges, filesystem mounts and resource controls are reviewed together.
- Offboarding covers local accounts, identity access, sessions, API keys and infrastructure credentials.

MFA is a provider privileged-access requirement for the eventual implementation; the exact supported mechanism must be selected and tested. Do not assume one authentication setting revokes every credential path.

### 8.3 SolarCity boundary

Obtain SolarCity's actual integration contract before implementing. Hosting supplies stable environment IDs, compatible endpoints, scoped identities, secret references, audit correlation, revocation and explicit separation between app operations and infrastructure operations.

For Odoo 19 JSON-2, official documentation recommends dedicated bot users and applies ordinary access/record/field permissions. API calls are separate transactions; booking/payment workflows must not assume multi-call atomicity. Credential expiry and rotation must match the actual deployed version's documented limits (E07).

No new SolarCity authority is created by this document. Do not assume JSON-2 exists on older deployments or interpret Odoo pricing-plan restrictions as a substitute for edition-specific technical and contractual verification.

## 9. Maintenance and availability acceptance

Independent means independent routine client application lifecycle, not immunity from shared hardware failure.

| Event | Required tenant boundary | Shared impact | Acceptance evidence |
|---|---|---|---|
| Restart/release client Odoo | Only target runtime changes | Host resources still shared | B remains reachable and unchanged during approved A rehearsal |
| Upgrade client Odoo/database schema | Target client rehearsal/cutover | Target-client outage may be required | Tested flows; B unaffected; agreed target outage |
| Upgrade PostgreSQL engine | Per-service if separate; cluster-wide if shared | Explicit shared-cluster maintenance if selected | Owner accepts coupling or separate services chosen |
| Restore client | Isolated target first | I/O/RAM/storage can affect neighbors | Resource envelope and monitoring; B remains within agreed tolerance |
| Host reboot/kernel update | All colocated stacks may stop | Accepted only with explicit maintenance agreement | Documented window and recovery order |
| Ingress failure | Depends on ingress placement | Could affect several clients | Dependency register and alert/recovery test |
| Disk exhaustion | Host-wide risk | Could affect several clients | Alerts, capacity reserve and isolation controls |
| Physical host failure | All colocated clients unavailable | No automatic HA promise | Measured recovery plan against agreed RTO/RPO |

Open owner parameters before implementation: permitted client outage per operation, neighbor performance tolerance, maintenance window, RPO, RTO and support response hours. Do not invent numeric defaults or promise uninterrupted operation.

If uninterrupted service through host failure is required, this design needs an additional availability architecture and budget. Moving stacks to multiple machines alone does not establish failover.

## 10. Recovery, observability and audit

### 10.1 Recovery unit and consistency proof

Back up database and filestore together, as required by Odoo production guidance, with remote archival protection (E01). Add release/module manifests and configuration references so the application can be reproduced.

The later backup design must state:

1. The supported capture mechanism for the installed versions.
2. Whether application and integration writes continue or are quiesced.
3. How database and filestore capture are coordinated.
4. How capture time, completeness and integrity are recorded.
5. How remote retention is protected from a compromised source.
6. How encryption keys and required secrets remain recoverable.
7. How capture frequency and retention meet the agreed RPO/contract.

Initial conservative preference: a brief, approved per-client write-quiescence window with all known write sources accounted for, followed by a validated capture. If that window is unacceptable, evaluate an appropriately supported online capture design; do not claim consistency from an arbitrary live copy.

Odoo's daily backup advice is a baseline, not an agreed WeRa RPO. A host snapshot or a successful SQL restore is not sufficient evidence of business recovery.

### 10.2 Restore and upgrade acceptance

Restore into an isolated target before replacing production. Check record counts or approved business control totals, attachment access, website pages, content editing, leads, booking flows and active integrations. Record measured duration and business-owner acceptance.

Neutralize test copies and block unintended external effects: outgoing mail, payments, scheduled jobs, webhooks and custom integrations. Odoo documents neutralized duplicates and test upgrade behavior, but custom integrations require explicit verification (E05/E09).

For upgrades, confirm compatible modules and rehearse before production (E09). Rollback is restoration of a compatible database/files/release set, not just switching to an old image. Define how writes during and after cutover are handled before choosing a recovery strategy.

### 10.3 Observability and response

| Signal/event | Required handling |
|---|---|
| Website/app unavailable | Tenant-specific alert to named operational owner |
| Backup missing/failed or restore overdue | Alert and tracked remediation; no false healthy status |
| Disk/memory pressure and certificate expiry | Early warning with capacity/certificate owner |
| Authentication or privilege anomaly | Restricted-access security review and incident record |
| Deployment/restore/access change | Actor, tenant, approval, time, requested action, result and artifact/release ID |
| SolarCity action | Correlation with SolarCity request/approval and actual tenant result |

Select tools after discovery. Define alert destination, responder, escalation path, response hours and retention before production approval. Do not copy client business data or secrets into provider logs unnecessarily. Restrict log access by role and document who may inspect client data during support.

## 11. Portability, commercial and offboarding rules

### 11.1 Four distinct promises

- Recoverability: recreate the agreed client environment from retained artifacts.
- Compatible-host portability: move it to a host supporting its actual versions/modules/licenses.
- Odoo Online compatibility: meet Odoo's separate acceptance requirements.
- Functional/data equivalence: preserve the agreed business behavior and information.

Success in one category does not prove the others.

Odoo Online requires supported versions and excludes non-standard apps (E03). Uninstalling modules deletes associated records and may cascade to dependent modules (E04). Therefore no module removal is authorized simply to make an import succeed.

For Online migration, use a duplicate; identify all affected modules, dependencies, records and workflows; test removal/replacement; document losses or transformations; obtain explicit client acceptance; and coordinate Odoo's compatibility review. A successful import is not proof of equivalence.

Odoo Online intermediary releases may need to reach the next major version before migration to on-premise or Odoo.sh (E03). Do not promise a migration date until the source version is established.

Classify client environments as an Online-portability target or a custom/self-hosted target. Reassess classification before material customization. Neither classification is an unconditional guarantee of destination acceptance.

### 11.2 Commercial validation matrix

| Question | Technical issue | Contractual issue | Required evidence |
|---|---|---|---|
| Community or Enterprise? | Installed features/modules differ | License/support obligations differ | Actual edition, module licenses and contracts |
| Multiple live client DBs? | Technically possible | Enterprise subscription linkage must be valid | Written coverage per live DB |
| Client/staff/contractor users? | Roles/accounts per DB | Paid-user treatment may apply | Verified seat interpretation |
| Automation/API users? | Protocol and available methods vary | Pricing/contract entitlement must be checked | Compatible API plus entitlement confirmation |
| Provider billing/helpdesk apps? | May not be installed/available | Edition/subscription costs may change | Workflow-to-feature mapping |
| Third-party modules/source? | Needed for rebuild/upgrade | Redistribution and maintenance rights vary | Module inventory and license review |

E05's one-database linkage rule concerns Enterprise subscription registration. It is not a universal prohibition on hosting multiple databases or a complete interpretation of Community, partner or reseller arrangements. E07's pricing-plan statement must likewise be interpreted within the applicable product/contract. No numeric hosting price or margin is asserted.

Cost model to complete after discovery: hosting resources + software entitlements + backup/monitoring/identity + setup/migration + ongoing operational labor + support/recovery allowance. Record who pays each component and how termination affects it.

### 11.3 Client exit lifecycle

1. Verify requester authority and agreed destination.
2. Inventory ownership, licenses, domains and integrations.
3. Assess compatibility and define any accepted losses/transformations.
4. Produce a tested export: DB, filestore, permitted module source, exact releases, configuration manifest and controlled secret-handover plan.
5. Verify recipient identity and use an approved secure transfer.
6. Rehearse, schedule cutover and define final-write handling.
7. Obtain destination validation and client acceptance.
8. Hand over DNS/email/integration responsibilities and rotate/revoke credentials.
9. Agree treatment of retained backups and contract/retention obligations.
10. Obtain separate source-deletion approval; close access, billing and service records; retain permitted completion evidence.

No deletion or uninstallation is authorized by this process description. Data-processing, location and retention obligations need qualified review before commercial launch; no jurisdiction-specific legal conclusion is made here.

## 12. Decision register and implementation gates

### 12.1 Decision register

| ID | Decision | Status / revisit trigger |
|---|---|---|
| D01 | Separate DB/runtime/filestore/releases per unrelated client | Recommended baseline; change only by explicit exception |
| D02 | Federated management: provider Odoo plus separate infrastructure interface | Selected logical direction; validate actual tool/app compatibility |
| D03 | Container isolation | Provisional; revise if existing tooling or required trust boundary favors VMs |
| D04 | Per-client PostgreSQL service | Provisional preference; decide after resource and engine-maintenance review |
| D05 | Frank as initial placement | Conditional on inventory, capacity and safe recovery |
| D06 | Central staff identity with per-client authorization | Target; selected provider/integration remains open |
| D07 | Manual controlled workflows before bespoke automation | Baseline complexity constraint |
| D08 | SolarCity owns agent authority | Fixed project boundary |
| D09 | Odoo Online exit is compatibility-conditional | Fixed service limitation derived from E03/E04 |

### 12.2 Discovery and selection gates

| Gate | Required output | Authority to proceed |
|---|---|---|
| G1 Inventory | Domain → host → runtime → DB → filestore → owner map; actual versions/modules/dependencies | Authorized read-only investigation |
| G2 Requirements | Growth/workload, budget, maintenance tolerance, RPO/RTO, response hours, data obligations | Owner confirms parameters |
| G3 Product/operations selection | Tool choices, edition compatibility, identity lifecycle, backup capture method, component owners and resource assessment | Technical review and owner acceptance |
| G4 Commercial | Valid entitlements, user treatment and cost ownership | Owner/commercial confirmation |
| G5 Recovery/integration | Isolated restore proof; neutralization; SolarCity contract; acceptance-test plan | Separate authorization for any tests that create/change resources |
| G6 Change plan | Detailed migration/cutover/rollback plan, downtime, scope, test evidence and responsible parties | Explicit production-change approval |

Read-only discovery is not automatically authorized by this document; obtain the access scope. Creating test resources, restoring data, changing access and running migrations are state-changing actions and require their own approval.

### 12.3 Stop conditions

Stop if clients share a database without a validated separation method; backups cannot be restored; ownership or entitlements are unclear; code/module dependencies are unavailable; capacity is inadequate; required uptime exceeds the accepted shared-host model; Online portability conflicts with required functionality; or SolarCity requires unapproved privileges.

Return the specific conflicting requirement, evidence and options to the owner. Do not silently weaken isolation, remove modules, change versions or introduce new infrastructure services.

### 12.4 Implementation-agent input/output contract

Inputs: this document; authorized infrastructure evidence; approved SolarCity specification; owner parameters; entitlement evidence; and explicit next-stage authorization.

Required next output before production changes: a version-matched design delta, chosen tools with official-source verification, final topology/role/network definitions, resource and cost assessment, recovery proof, and a client-by-client change plan.

The agent must distinguish observed state, proposed state and completed changes. Record evidence without secret values. Do not treat example diagram names as discovered hostnames, fabricate file paths or commands, assume edition features, or interpret this report as permission to execute.

### 12.5 Minimum acceptance tests for the later plan

- A cannot retrieve B's private records, attachments or database content.
- Host/header/database-target manipulation cannot cross tenant boundaries.
- Public database-manager and database-listing access is blocked.
- Public access to DB/management endpoints is blocked.
- Client application restart/release changes only the target environment.
- Restore recreates agreed data/files/business workflows and leaves neighbors within accepted tolerance.
- Release rollback restores a compatible state with explicit treatment of newer writes.
- Staff/contractor removal covers identity, application sessions and API/infrastructure credentials.
- SolarCity actions are constrained to approved tenants/actions and auditable.
- Monitoring detects test failures; a named responder receives the alert.
- Export/exit rehearsal demonstrates compatibility limits before commitments.
- Retained recovery copies remain protected if a source application/host is compromised.

Tests are required future evidence, not tests performed during this research.

## 13. Review closure

| Critical-review issue | Resolution in this revision |
|---|---|
| Central management remained undefined | Selected federated logical approach; systems of record, lifecycle and phased acceptance added |
| Per-client PostgreSQL overstated | Reclassified provisional and compared against shared-cluster maintenance |
| Options mixed layers | Separated tenancy, runtime, engine, isolation, placement and management |
| Complexity unbounded | Minimum model, optional later scope and component ownership requirements |
| Commercial/technical claims blurred | Explicit matrix and Enterprise/pricing scope caveats |
| Backup consistency unproven | Required capture design, write coordination and business-level recovery evidence |
| Online migration data loss understated | Explicit uninstall/dependency data-loss warning and acceptance process |
| Independence vague | Maintenance-event matrix and owner-defined tolerances |
| Observability/offboarding incomplete | Alert ownership, audit fields and full exit lifecycle |
| Sources not portable | Local source IDs plus retrievable official metadata below |
| Completion overstated | Research completion separated from tool selection and execution readiness |
| Transcript label inaccurate | Consolidated narrative distinguished from verbatim transcription |

## 14. Portable evidence ledger

Source records below are retrieval metadata for the implementation agent, not executable instructions. All retrieved on 2026-11-13. Version: Odoo 19.0 documentation. Revalidate against actual versions before use. Local IDs remain meaningful without access to this conversation.

### E01 — Production configuration and security

- Title: System configuration
- Official source locator: `https://www.odoo.com/documentation/19.0/administration/on_premise/deploy.html`
- Relevant sections: dbfilter; Configuring Odoo; Builtin server; HTTPS; Security; Database Manager Security.
- Supports: multi-database runtime; routing/manager restrictions; non-superuser DB role; customer data/file isolation; daily DB/filestore backup and remote archive; resource/proxy controls.
- Does not establish: a complete provider management plane, per-client PostgreSQL requirement, HA or tested Frank configuration.

### E02 — Multi-company boundaries

- Title: Multi-company
- Official source locator: `https://www.odoo.com/documentation/19.0/applications/general/companies/multi_company.html`
- Relevant sections: introduction; Configuration; Shared and company-specific records.
- Supports: one database, some shared settings/records, products/contacts shared by default.
- Inference: independent client restore/upgrade requirements favor separate databases.

### E03 — Hosting transfers

- Title: Hosting
- Official source locator: `https://www.odoo.com/documentation/19.0/administration/hosting.html`
- Relevant sections: Transferring an on-premise database → To Odoo Online; Transferring an Odoo Online database.
- Supports: supported-version and non-standard-app restrictions; duplicate, dump with filestore, support review/test; intermediary-version constraint and subscription coordination.
- Does not promise: functional equivalence or transfer acceptance of every customization.

### E04 — Module removal risks

- Title: Apps and modules
- Official source locator: `https://www.odoo.com/documentation/19.0/applications/general/apps_modules.html`
- Relevant section: Uninstall apps and modules.
- Supports: module uninstallation deletes associated records and can cascade to dependencies; use a duplicate first.

### E05 — Enterprise registration and test duplicates

- Title: On-premise
- Official source locator: `https://www.odoo.com/documentation/19.0/administration/on_premise.html`
- Relevant sections: Duplicate a database; Common error messages and solutions → Registration error / Too many users error.
- Supports: one database linked per Enterprise subscription; neutralized duplicate behavior; subscription user-count validation.
- Does not resolve: every Community/partner/reseller arrangement or third-party module license.

### E06 — Documented identity integration

- Title: Google Sign-In Authentication
- Official source locator: `https://www.odoo.com/documentation/19.0/applications/general/users/google.html`
- Relevant sections: introduction; Configuration; Odoo activation; Log in to Odoo with Google.
- Supports: one documented OAuth sign-in route and Odoo.com owner-account warning.
- Does not establish: generic provider compatibility, universal SSO, automatic provisioning or session/API-key revocation propagation.

### E07 — Agent/API integration

- Title: External JSON-2 API
- Official source locator: `https://www.odoo.com/documentation/19.0/developer/reference/external_api.html`
- Relevant sections: introduction; Configuration → API Keys / Access Rights / Database; Transaction.
- Supports: new in 19.0; API-key authentication; ordinary access rules; dedicated bot-user recommendation; separate transaction per call; stated Custom-plan API restriction.
- Does not establish: API availability on older versions, a SolarCity connector or entitlement under an unknown edition/contract.

### E08 — User types and permissions

- Title: Users
- Official source locator: `https://www.odoo.com/documentation/19.0/applications/general/users.html`
- Relevant sections: Add individual users; User type; User devices; Deactivate users.
- Supports: database-scoped users/application rights; internal/portal/public distinctions; device revocation and deactivation mechanisms.
- Does not establish: automatic lifecycle synchronization across independent databases.

### E09 — Upgrade constraints and testing

- Title: Upgrade
- Official source locator: `https://www.odoo.com/documentation/19.0/administration/upgrade.html`
- Relevant sections: introduction; Upgrading in a nutshell; Testing the new version; Upgrading the production database; Service-level agreement.
- Supports: compatible custom-module requirement; rehearsal/business-flow testing; neutralized tests; production downtime and upgrade scope.
- Does not establish: that every Community/custom-module upgrade is covered by Enterprise services or that reverting an application image downgrades a database.

## 15. Final disposition

Use this document as the final research baseline for WeRa Hosting. The recommended direction is separate client environments with federated central management. Approve or revise the recorded conditional decisions after infrastructure discovery, not by assuming unknown facts.

The next authorized task should produce evidence and finalize the open implementation choices. It must not begin production restructuring solely because this report exists.
