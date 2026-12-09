# WeRa Hosting
## Shared Odoo Platform — Project Brief and Implementation-Agent Handoff

Version: 3.0  
Date: 14 November 2026  
Status: Revised architecture baseline following the owner's explicit decision  
Format: Markdown for the subsequent implementation agent  
Supersedes: Version 2.0 and the earlier separate-client-stack recommendation  
Authorization: Architecture direction only; no production changes authorized

## 1. Executive decision

WeRa Hosting will prioritize the simplest native administrative experience: one shared Odoo environment and one shared database, with carefully configured multi-company and multi-website separation.

WeRa administrators should manage participating companies and websites through one Odoo backend. Client operators should access their own website and permitted business applications without access to other clients' private information or management functions.

The separate-client-stack architecture is no longer the baseline. A separate fleet-management interface, cross-database single sign-on, and per-client runtime/database services are not required for the initial shared-platform design.

Client confidentiality remains mandatory. Independent deployment lifecycles do not: the owner has accepted a shared application/database lifecycle in exchange for simpler central administration.

This document consolidates the agreed direction and rewrites the earlier report. It does not establish that the current installations have been inspected, that consolidation is technically straightforward, or that a permissions design has already been verified.

## 2. Consolidated project narrative

This is an edited narrative based on the recording and subsequent owner decisions, not a verbatim transcript.

Inteligente is a consultancy, research and development company organized around Human Center and Automation Surface. Human Center helps people understand and apply innovation. Automation Surface helps organizations adopt AI automation for processes, workflows and tasks.

Clients also request websites and associated business applications. Fonseca Gardens and InvisibleCity websites currently run on Frank, the provider's own machine. Relevant domains are inteligente.site, FonsecaGardens.pt and INVISIBLECITY.SITE. InvisibleCity is also referred to as InCity.

WeRa Hosting, under WeRa Global, covers the immediate organization of these services and a foundation for a future managed hosting business. The selected approach is now to manage participating companies and websites within one shared Odoo database.

Each client needs to edit its website content, manage leads and bookings, and use its assigned business applications. Clients must not see or edit other clients' private information. WeRa administrators need a single backend for authorized cross-client work. Designers, developers and other contributors need explicitly assigned access.

Support should be organized centrally in WeRa's Odoo, with clear client access points. SolarCity (City of Light) remains authoritative for agent permissions and operating policies.

Filantropiasolar runs on another machine. It is not automatically included in the initial consolidation. Its inclusion requires a later review of its current implementation and requirements.

Clients may request migration to Odoo Online or another provider. Under the selected shared database model, leaving clients require an assessed separation/migration project rather than an assumed standalone database transfer.

This task produces the revised research baseline and agent handoff. Current infrastructure evidence will be supplied later. No restructuring is performed by this document.

## 3. Decision change and requirement reconciliation

### 3.1 Retained requirements

- One native administrative backend for participating clients and websites.
- Client-specific website domains and branding.
- Client access to assigned content, leads, bookings and business applications.
- No cross-client exposure of private information or management functions.
- Named staff and contractor access with defined assignments.
- Central provider support and service coordination.
- SolarCity integration under its existing governance.
- Documented backup, recovery, change and client-exit procedures.
- Minimal unnecessary operational and integration complexity.

### 3.2 Requirements explicitly changed

| Previous requirement or design | Revised baseline |
|---|---|
| Separate client environments preferred | Shared database/application environment selected |
| Independent application upgrades | Shared upgrade lifecycle accepted |
| Independent full-database restore per client | Full shared-platform recovery is baseline; selective recovery requires separate assessment |
| Straightforward per-client deployment move | Client exit may require data/content separation and transformation |
| Separate runtimes and database services | Not required for participating clients |
| Separate infrastructure-management portal for routine cross-client access | Not required for the initial native Odoo administration objective |
| Multi-machine client fleet as the initial platform | Deferred; first implement the shared-platform model |

### 3.3 Important distinction

Shared maintenance does not mean shared private data. The chosen architecture accepts operational coupling but does not relax confidentiality or permit accidental cross-client access.

This document does not guarantee that every desired client self-service permission can be granted safely in the actual installed applications. Where the permissions cannot be demonstrated to satisfy confidentiality, retain that operation with WeRa administrators or return the conflict to the owner. Do not silently weaken the isolation requirement.

## 4. Entities and initial scope

| Entity | Identifier | Proposed treatment |
|---|---|---|
| Umbrella organization | WeRa Global | Provider organizational context |
| Hosting project | WeRa Hosting | Shared managed Odoo platform |
| Provider website | wera.global | Proposed central service/support presence |
| Consultancy | Inteligente | Proposed company/workspace in shared platform |
| Consultancy website | inteligente.site | Proposed participating website |
| Client | Fonseca Gardens | Proposed client company/workspace |
| Client website | FonsecaGardens.pt | Assigned website |
| Client | InvisibleCity / InCity | Proposed client company/workspace |
| Client website | INVISIBLECITY.SITE | Assigned website |
| Existing machine | Frank | Candidate shared-platform host; inspect first |
| Agent framework | SolarCity (City of Light) | External policy and integration authority |
| Other project | Filantropiasolar | Outside initial consolidation pending review |

Company/workspace names in this report are logical administrative labels. Before creating accounting or legal company records, confirm the legal entities, accounting requirements and any required parent relationships. Do not infer legal ownership from this diagram or create a parent/branch hierarchy merely for visual convenience.

Existing runtime, edition, version, database arrangement, website configuration, modules and hosting location of every workload remain to be verified. Do not assume all listed websites already share a compatible environment.

## 5. Proposed logical architecture

```mermaid
flowchart TB
    Staff[WeRa administrators and assigned contributors] --> Backend[One Odoo backend]
    Users[Client operators and public visitors] --> Domains[Client-specific domains and HTTPS]
    Domains --> Odoo[Shared Odoo application environment]
    Backend --> Odoo
    Odoo --> DB[One shared database]
    Odoo --> Files[Managed application files and filestore]
    DB --> WG[WeRa Global company and service records]
    DB --> I[Inteligente company and website records]
    DB --> FG[Fonseca Gardens company and website records]
    DB --> IC[InvisibleCity company and website records]
    Solar[SolarCity approved integration] -->|Explicit company and website target| Odoo
    Recovery[Protected backup and recovery process] --> DB
    Recovery --> Files
```

The company boxes are logical record/access scopes inside the same database. They are not separate databases, security containers or independently restorable deployments.

### 5.1 Central administrator experience

Target behavior:

1. Administrator signs in to the shared backend.
2. Administrator sees only the companies and functions for which that named account is authorized.
3. Administrator selects the intended company and website before working.
4. Cross-client administrative tasks remain in the same backend.
5. Changes to shared configuration require explicit recognition of platform-wide impact.

No universal shared administrator password is required or permitted by the proposed operating model. Use named accounts and distinguish everyday administration from emergency/elevated access.

### 5.2 Client experience

Target behavior:

1. Client visits its own domain and signs in.
2. Client sees its assigned website and permitted application records.
3. Client can perform approved content, lead, booking and business workflows.
4. Client cannot select or administer unrelated companies or websites.
5. A copied URL, direct backend link, search, export or API request must not bypass those restrictions.

Domain routing and interface filtering must not be treated as the sole confidentiality controls. The implementation must validate server-side access for the actual applications and record types.

## 6. Architectural assessment and evidence boundaries

This section carries forward the official Odoo documentation baseline from the earlier research. It distinguishes documented platform capabilities from the newly selected service model. It is not a fresh audit of current software.

### 6.1 Why shared multi-company/multi-website now fits the priority

Odoo documents multiple companies in one database and multiple websites within one database. The authorized company/website switching model is the native direction that best matches the owner's revised priority: one backend rather than separate client sessions and fleet navigation. See evidence records E01 and E02.

The choice is not presented as the strongest isolation architecture. It is a deliberate simplification with shared upgrade/recovery consequences.

### 6.2 Shared-record behavior must be controlled

Odoo's multi-company documentation describes records that can be shared between companies, including default sharing of new contacts/products unless company-restricted. Its website documentation also describes website-specific and shared content/settings. See E01/E02.

Consequently, the implementation must inventory actual sharing behavior by record type. Company and website fields, where present, must be populated and tested according to an explicit policy. A company label alone is not accepted as proof of isolation.

### 6.3 Applications and customizations require individual review

Odoo's developer guidance addresses multi-company consistency and security rules. See E03/E04. Verify every installed application and customization that stores private client information, exposes a controller, generates a report, creates a record or performs background work.

Do not assume an application is suitable for unrelated-client self-service simply because it supports company selection. Any unresolved permission boundary is a release blocker for that client-facing function.

### 6.4 Alternatives retained as exceptions

| Alternative | When to reconsider |
|---|---|
| Separate client environment | A required app cannot safely isolate client access; client requires independent upgrades/restores; contract requires stronger separation |
| Separate hosting service | Workload/cost/support conditions make shared-platform participation unsuitable |
| Provider-managed operation without client backend editing | A narrow administrative permission cannot safely be delegated |

An exception requires an explicit owner decision and a corresponding service limitation or revised architecture. It must not be introduced silently during implementation.

## 7. Configuration and access design

### 7.1 Mandatory planning artifacts

Before configuring client access, produce:

- Company and website mapping, including domains and ownership.
- User-role and allowed-company matrix.
- Application-by-application permissions matrix.
- Record-sharing policy.
- Website-content/publication policy.
- Background-job and integration targeting inventory.
- Shared-settings register with change owners.
- Client-role acceptance tests.

### 7.2 Role matrix

| Role | Intended scope | Explicit restrictions |
|---|---|---|
| Platform owner / emergency administrator | Approved full-platform administration | Controlled use; not a shared everyday identity |
| WeRa service administrator | Authorized cross-client work | No unrestricted system changes unless assigned |
| Client operator | Assigned company/website and business apps | No unrelated company/website access; no user/security/system administration by default |
| Designer | Explicitly assigned website work | No unrelated content or private business records |
| Developer | Approved staging and production task scope | Elevated capability separately authorized |
| Support operator | Central support records and approved client context | Chat access does not itself authorize app/hosting changes |
| Client's external customer | Intended public/portal functions | No backend company administration |
| SolarCity agent | Approved company/website/actions | No implied platform-wide privileges |

Actual Odoo groups, ACLs, record rules and menu visibility must be mapped after inspection. Do not invent group names or assume portal roles provide backend application editing. See E05.

### 7.3 Record-sharing policy

Default service intent: private client records are not shared between unrelated clients. Public website content is public only where intentionally published.

| Record family | Required policy |
|---|---|
| Leads, opportunities and bookings | Assigned client ownership and tested access |
| Contacts and organizations | Separate provider commercial contacts from client-owned customer records; approve any sharing explicitly |
| Products/services/pricelists | Client-specific unless sharing is intentional and safe |
| Pages, menus, forms, media and templates | Website association/publication behavior reviewed per actual record type |
| Attachments, messages and activities | Follow intended business-record scope; test direct links and notifications |
| Documents and reports | Verify query scope, exports, downloads and email recipients |
| Email, aliases and automated communications | Correct company branding, sender, recipients and target records |
| Provider support and billing | Visible only to authorized provider roles and intended client recipients |
| Configuration and integration credentials | Platform administration only, except narrowly approved delegation |

Where an Odoo record type lacks the required native separation, document the gap and approved treatment. Do not broadly rewrite core security or add unreviewed custom rules merely to pass a superficial interface check.

### 7.4 Shared settings

Maintain a register of settings that can affect more than one company or website. Include the actual installed modules, authentication, scheduled work, outgoing mail, reports, shared templates, integrations, assets and database administration.

Clients must not receive broad settings or administration privileges merely to complete a limited website task. If a workflow requires excessive privilege, redesign delegation or have WeRa perform the operation.

## 8. Central support and SolarCity

### 8.1 WeRa Support

Design a centrally operated WeRa Hosting Support channel associated with the provider service. Provide an explicit support entry point for client operators, such as an agreed support page or link.

The target is one provider support workflow, not automatic insertion of a chat widget on every website. Do not place WeRa hosting support on clients' public pages by default: public visitors may need the client's own sales/service channel instead.

Odoo's Live Chat documentation describes channel operators, rules, external widgets and direct chat links. See E06. The exact channel-to-website configuration and operator access must be tested in the shared platform.

Required decisions:

- Which pages show WeRa hosting support?
- How are client operators distinguished from public visitors?
- How is client identity verified and associated with a conversation?
- Who can see transcripts and related records?
- When does a conversation become a tracked service request?
- What authorizes a requested change?

A conversation, company name or claimed website ownership is not sufficient authorization for a privileged change.

### 8.2 SolarCity targeting

SolarCity remains authoritative for approvals, execution policy and tool use. The shared platform must supply and validate the exact company, website, requester and operation target.

Before implementing, obtain the actual SolarCity contract and map it to:

- Allowed companies and application permissions.
- Correct company context for reads and writes.
- Website-specific targeting.
- Credentials and rotation/revocation.
- Approval/audit correlation.
- Error handling and duplicate-action prevention.
- Separation between business-app changes and host/database administration.

Do not grant all-company administrator access simply because the platform uses one database. Odoo 19 JSON-2 is version-specific, uses ordinary access controls and has separate transactions per call; inspect the actual version and permitted integration protocol. See E07.

## 9. Maintenance, recovery and service limitations

### 9.1 Shared lifecycle

| Event | Accepted model |
|---|---|
| Company/website-specific content change | Target one client; check no unintended shared-record effect |
| Application installation or update | Evaluate platform-wide impact before execution |
| Odoo version upgrade | Shared project with representative tests for every participating client |
| Database restore | Full-platform recovery unless a separately approved selective-recovery procedure exists |
| Host failure or shared storage failure | May affect all participating websites |
| Individual client exit | Scoped separation/migration project |

No guarantee of independent client application versions, zero interruption or client-only full-database rollback is made.

### 9.2 Backup design

Protect the shared database and filestore together, plus application/module release information, configuration references and recoverable secrets. Odoo production guidance includes database/filestore backups and protected remote archival storage. See E08.

The implementation plan must define capture consistency, frequency, retention, encryption/key recovery, remote access/deletion authority, restore duration and validation. RPO/RTO and permitted downtime remain owner decisions.

Full-platform restore affects all companies. If only one client has an incident, do not overwrite the live shared database to recover that client without evaluating effects on all other clients and obtaining explicit authorization.

A possible selective-recovery investigation may restore an older copy into isolation and assess controlled record/content recovery. This is a procedure to evaluate, not a promised capability or an instruction to copy arbitrary rows between databases.

### 9.3 Testing and change control

Use a protected test environment with production-like configuration and appropriately controlled data. Ensure test copies do not send real messages, take payments, duplicate bookings or call live external integrations.

Odoo upgrades require compatible custom modules and rehearsal. See E09. For shared-platform changes, test every participating client's critical workflows, not just the provider site.

Before production changes, record scope, affected clients, maintenance window, backup/recovery evidence, rollback limits, responsible person and approval. Restoring an older shared database may discard newer writes across clients; account for that explicitly.

## 10. Client exit and portability

### 10.1 Revised commitment

Clients may request migration. WeRa will assess and plan separation of their website, records, media, users and required applications from the shared platform.

Do not promise a client a ready-made standalone database backup, instant migration, unchanged functionality on every host or independent full-database restore. Those assumptions do not match the selected shared model.

### 10.2 Separation assessment

Identify:

- Client-owned versus shared records.
- Application dependencies and custom modules.
- Website assets, templates, media, forms and menus.
- Customer/booking/history/attachment requirements.
- Shared contacts, references and external identifiers.
- Users, credentials and access transitions.
- Destination version, edition, feature and licensing compatibility.
- Data completeness, privacy and deletion criteria.

A full shared database contains other clients' information and must not be handed to a leaving client or its new provider as the default export.

### 10.3 Odoo Online constraints

Odoo Online excludes non-standard apps and requires version/compatibility checks. Module uninstallation can delete records and dependent modules. See E10/E11.

Perform any compatibility experiment on a protected copy, document transformations/losses, verify the isolated client's destination package and obtain acceptance. A successful import does not establish equivalent business behavior or complete historical data.

### 10.4 Exit workflow

Verify authority → assess scope and destination → define isolation/export method → rehearse → validate completeness and privacy → approve cutover → transfer securely → obtain client acceptance → rotate/revoke access → agree retained backups → separately authorize source-data deletion → close service/billing records.

Do not delete linked records from the shared system until the effect on other companies, legal/retention duties and recovery copies has been evaluated. No deletion is authorized by this document.

## 11. Operations, commercial and complexity controls

### 11.1 Minimum operating model

Required initially:

- One maintained shared environment and protected test environment.
- Explicit company/website/user mappings.
- Named administrators and restricted client roles.
- Remote backups and a demonstrated full restore.
- Availability, resource, certificate and backup alerts.
- Logged approvals and changes.
- Central provider support records and clear response ownership.
- A documented incident and client-exit process.

Not required initially: per-client runtimes/DB services, cross-database staff SSO, a bespoke management portal, distributed scheduling or a fleet-wide action gateway.

The later deployment plan may use standard host monitoring and backup interfaces. These are operational tools, not a substitute for the selected single Odoo administrative backend.

### 11.2 Observability and audit

Track shared-platform availability and each domain's user-visible behavior. Alert on failed backups, expiring certificates, storage pressure and application failures. Record actor, company, website, action, approval reference, result and relevant release/configuration change.

Restrict access to client business data and logs. Define alert recipients, escalation, response hours and retention before production approval.

### 11.3 Commercial checks

Confirm the installed/target edition, subscription scope, enabled apps, multi-company entitlement, backend user treatment, contractor/support/agent accounts, API rights and third-party module licenses.

One shared database is not assumed to make all users, apps or integrations free or commercially covered. The Enterprise registration documentation's one-database linkage rule does not by itself resolve pricing or hosting-provider contractual rights. See E12.

Commercial service descriptions must disclose shared maintenance, recovery limits and the assessed nature of client exits. Budget, support capacity and pricing remain to be established.

## 12. Implementation-agent handoff

### 12.1 First task: read-only discovery, separately authorized

Collect a redacted evidence inventory:

| Category | Required evidence |
|---|---|
| Hosts | Frank and relevant machines; OS, capacity, storage, runtime and load |
| Odoo | Exact versions/editions, startup/deployment, installed/custom modules |
| Data | Existing databases, company mappings, filestores, volumes and record ownership |
| Websites | Domains, DNS, HTTPS, canonical URLs, aliases, forms and routing |
| Access | Users, groups, allowed/default companies, elevated roles and existing sharing |
| Integrations | Mail, payments, bookings, callbacks, APIs, scheduled jobs and agents |
| Recovery | Backup contents, consistency, retention, archive permissions and restore evidence |
| Commercial | Entitlements, user treatment and third-party module rights |
| Owner parameters | Growth, traffic, budget, downtime, RPO/RTO and response hours |
| SolarCity | Approved targeting, credential, approval and audit specification |

Do not store secret values in reports or source control.

### 12.2 Required design output before changes

The implementation agent must produce:

1. Observed current-state map and version-matched evidence.
2. Consolidation feasibility, including incompatibilities and migration complexity.
3. Final company/website/legal-entity mapping.
4. Access and record-sharing matrices for actual installed applications.
5. Required configuration/customization with justification and upgrade impact.
6. Client-by-client migration/consolidation sequence.
7. Test-copy neutralization and confidentiality test plan.
8. Backup/recovery method and demonstrated rehearsal.
9. Shared-change rollback plan, downtime and treatment of intervening writes.
10. Support and SolarCity configuration plan.
11. Commercial/capacity assessment and unresolved owner decisions.
12. Explicit production-change approval request.

Do not assume existing databases can simply be merged. Data conflicts, identifiers, dependencies and record ownership require an assessed migration design.

### 12.3 Acceptance tests

Use named test accounts for each role and client. Administrator-only tests are insufficient.

- A client cannot select another client's company/website or access it by copied URL.
- Search, exports, reports and APIs do not reveal another client's private records.
- Attachments, activities, messages, notifications and document links obey intended access.
- Website editing, menus, media, forms and publication affect only intended content.
- Leads, bookings and customer records are assigned correctly from every domain.
- Shared/public records match the approved policy; no accidental default sharing persists.
- Client operators cannot change platform/security settings or grant themselves broader access.
- Emails, generated links and reports use the intended branding, recipients and target website.
- Support conversations remain within approved operator/client visibility.
- SolarCity actions use the approved company/website context and cannot cross scope.
- Client deactivation/revocation removes the intended access without affecting others.
- Shared restore and representative workflows pass a recorded rehearsal.
- Approved consolidation tests reconcile client data and verify absence of unrelated data in exports.

Pass/fail evidence must identify the tested application version, account, record and expected scope. Do not rely on hiding menus as proof that backend access is blocked.

### 12.4 Stop conditions

Stop and return to the owner if:

- Required client editing or app usage cannot be safely restricted.
- A module/customization bypasses or lacks necessary company/website controls.
- Existing versions, data ownership or dependencies make the proposed consolidation unsafe.
- Backups or full recovery cannot be demonstrated.
- Capacity or contracts do not support the shared platform.
- A client requires independent upgrades/restores inconsistent with the chosen model.
- Necessary custom security work defeats the simplicity objective.
- Exit requirements cannot be met without unauthorized exposure of other clients' data.
- SolarCity requires permissions broader than approved.

Present the conflict and options. Do not silently expose records, grant administrator rights, remove modules, discard history or substitute the previous separate-stack architecture.

### 12.5 Authorization gates

Architecture direction is approved. Access to evidence, test-resource creation, data copying, restore rehearsals, permissions changes, migrations and production changes each require appropriate explicit authorization. This document does not supply those approvals.

## 13. Decision register

| ID | Decision | Status |
|---|---|---|
| D01 | One shared database and Odoo administrative environment | Owner-selected baseline |
| D02 | Multi-company and multi-website separation | Required design approach; actual safety must be tested |
| D03 | Shared maintenance/upgrade/recovery lifecycle | Accepted trade-off |
| D04 | Client confidentiality remains mandatory | Non-negotiable acceptance condition |
| D05 | Native one-backend experience over separate fleet management | Selected priority |
| D06 | Frank is candidate host | Conditional on discovery/capacity/recovery |
| D07 | Filantropiasolar excluded from initial consolidation | Review separately before inclusion |
| D08 | Client exit is assessed separation/migration | Explicit service limitation |
| D09 | WeRa Support centrally organized | Detailed visibility/entry-point configuration pending |
| D10 | SolarCity owns agent governance | Unchanged project boundary |
| D11 | Production restructuring requires separate approval | Mandatory gate |

## 14. Portable evidence metadata

These records carry forward the official documentation used in the preceding research and clarification stages. They are source locators for independent verification, not an assertion that the current infrastructure has those versions or features. Baseline: Odoo 19.0. Prior research consulted 13–14 November 2026. Revalidate against actual deployed and target versions before implementation.

### E01 — Multi-company
- Official locator: `https://www.odoo.com/documentation/19.0/applications/general/companies/multi_company.html`
- Relevant topics: companies in one database; company selection; shared/company-specific records; products/contacts default sharing.
- Supports: native consolidated company administration and the need for explicit sharing policy.

### E02 — Multiple websites
- Official locator: `https://www.odoo.com/documentation/19.0/applications/websites/website/configuration/multi_website.html`
- Relevant topics: websites in one database; website selection; website-specific configuration and content sharing.
- Supports: native multi-website direction, not proof of client isolation for every installed feature.

### E03 — Multi-company Guidelines
- Official locator: `https://www.odoo.com/documentation/19.0/developer/howtos/company.html`
- Relevant topics: company context, consistency, company-dependent behavior and security rules.
- Supports: application/custom-module review for correct multi-company behavior.

### E04 — Security in Odoo
- Official locator: `https://www.odoo.com/documentation/19.0/developer/reference/backend/security.html`
- Relevant topics: access rights, record rules, field access and security pitfalls.
- Supports: backend permissions testing rather than reliance on menu visibility alone.

### E05 — Users
- Official locator: `https://www.odoo.com/documentation/19.0/applications/general/users.html`
- Relevant topics: users, application rights, internal/portal/public types and deactivation.
- Supports: role mapping and the distinction between client operators and external portal users.

### E06 — Live Chat
- Official locator: `https://www.odoo.com/documentation/19.0/applications/websites/livechat.html`
- Relevant topics: operators, channel rules, widgets and direct chat links.
- Supports: centralized support design; does not establish automatic safe placement on every site.

### E07 — External JSON-2 API
- Official locator: `https://www.odoo.com/documentation/19.0/developer/reference/external_api.html`
- Relevant topics: new-in-19 API, API keys, access rights, bot users and separate transactions.
- Supports: version-aware scoped integration; not an approved SolarCity connector.

### E08 — System configuration
- Official locator: `https://www.odoo.com/documentation/19.0/administration/on_premise/deploy.html`
- Relevant topics: HTTPS, production workers/resource settings, database selection, manager security, backups and remote archives.
- Supports: shared-platform hardening/recovery baseline; not a verified Frank configuration.

### E09 — Upgrade
- Official locator: `https://www.odoo.com/documentation/19.0/administration/upgrade.html`
- Relevant topics: compatible custom modules, testing and production upgrades.
- Supports: shared-client regression testing and controlled production upgrades.

### E10 — Hosting
- Official locator: `https://www.odoo.com/documentation/19.0/administration/hosting.html`
- Relevant topics: changing hosting, non-standard app restrictions, supported versions and Online transfer review.
- Supports: destination compatibility constraints; not a complete shared-database client-extraction method.

### E11 — Apps and modules
- Official locator: `https://www.odoo.com/documentation/19.0/applications/general/apps_modules.html`
- Relevant topic: uninstalling apps/modules, record deletion and dependency effects.
- Supports: explicit data-loss assessment before any portability-related uninstall.

### E12 — On-premise
- Official locator: `https://www.odoo.com/documentation/19.0/administration/on_premise.html`
- Relevant topics: Enterprise registration, subscription linkage, duplicate/test behavior and user validation.
- Supports: commercial verification and test-copy precautions; not a complete service-provider contract interpretation.

## 15. Final disposition

The previous separate-environment recommendation is withdrawn as the default. The current approved direction is one centrally administered shared Odoo platform with carefully configured and tested multi-company/multi-website boundaries.

The next implementation-agent task is authorized discovery and a detailed consolidation/configuration plan, followed by explicit approval before changes. Confidentiality is a release gate. Operational independence is no longer promised. Simplicity must be measured by the complete operating model, including the security configuration required to make client self-service safe.
