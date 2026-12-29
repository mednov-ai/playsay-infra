# Honey School Dev Runbook

Dev RF classroom routing uses `dev.online.honeyschool.ru` with independent Selectel TURN and dev-only credentials. The dev API enables `rf-two-hop` signaling/collaboration and `rf-turn-relay` media for the RF origin; `dev.online.honey.school` remains the direct baseline. Canonical authentication remains `dev.ops.honey.school/keycloak/realms/playsay`. Roll back the dev routing modes and RF public URL through GitOps; do not change production values or rotate production TURN credentials. Dev-only GeoIP entry is enabled with a validated local IPinfo MMDB; production entry remains disabled. See [2026-09-06 acceptance](../migrations/ax41/evidence/20260906-dev-geoip-acceptance.md). Provision the IPinfo token only in `/etc/honeyschool/secrets/ipinfo-lite-download-token` on AX41 (root, `0600`), never in Git or command arguments. Provider-issued 14-character tokens are valid; do not impose a 16-character minimum. Token provisioning alone must not activate redirects or reload nginx.

### DEV stack upgrade and follow-up (2026-11-04)

**DEV stack upgrade, updated 2026-11-04:** the owner authorized this DEV
rollout and accepted PostgreSQL and Keycloak findings also present in their
current images, without custom product rebuilds. This is unresolved risk for
this hotfix, not a general exception or production authorization. The exact
baseline comparisons, candidate findings and raw scans are retained in
[container security evidence](../migrations/ax41/evidence/security/20261103-stack-upgrade/README.md).
New findings, scan errors and candidate-specific delivery gates remain
blocking for subsequent releases. DEV was updated and admission reopened;
backups, restore and lesson acceptance are recorded in
[DEV rollout evidence](../migrations/ax41/evidence/20261104-stack-upgrade-dev-rollout.md).
Production release01.007.25 is now accepted; see the current production record below. The original
upstream LiveKit image's HTTP/2 dependency is not covered by that acceptance;
use the pinned, scanned LiveKit security rebuild.
The LiveKit chart accepts an optional `image.digest`; when present it renders
`repository@sha256:...` and rejects malformed digests. The existing DEV and
production tag renders are unchanged while that value is empty. Set a digest
only to the exact CI-built, fully scanned image after its source and delivery
gates pass.
The prepared `playsay-livekit-image` Jenkins job builds from exact infra and
platform branch heads and scans before its optional image-only publication.
It cannot update GitOps or deploy. The job is not a substitute for the
cross-service security, backup, admission, route and acceptance gates. Build
#4 published the scanned digest
`sha256:5bd1c9b8248dd70583d63fa1462104efd41f5d077d9cc7f16135cbb83932e6fe`;
its source revisions and scan evidence are recorded in the linked security
evidence. Publication does not establish DEV deployment or media acceptance.
The private LiveKit image requires `ghcr-pull-secret` in the `livekit`
namespace, not only in `playsay-dev`. The DEV chart creates the namespace-scoped
SealedSecret using the existing DEV registry credential; keep plaintext out of
Git and verify the pull secret and image digest before accepting the rollout.
The production chart does not render the DEV credential. A separate
production-scoped SealedSecret is staged under
`migrations/ax41/staged/stack-upgrade/livekit-prod-registry-sealedsecret.json`;
it was derived from the existing production registry credential and validated
with the production controller. It is inert until explicitly incorporated into
the reviewed production GitOps release. After reconciliation, compare the
resulting secret to the production source in memory without printing values.
The staged `livekit-prod-values.yaml` combines this ciphertext with the pinned
LiveKit image; it is not part of the active production value files. The chart
rejects simultaneous DEV and production registry credentials, while its
existing DEV and PROD renders remain unchanged until the override is selected.

The separate `playsay-keycloak-image` job is limited to image-only publication
for the authorized DEV hotfix branch. Its pipeline rejects any attempt to use
this job for deployment. It scans the exact unpublished archive, retains raw
reports, allows only the owner's three exact matching Keycloak OS findings,
checks the current source branch head, and verifies the registry digest.
Its result alone does not switch Keycloak or authorize an identity database
cutover.

Both environments currently use CloudNativePG operator 1.29.1, which is
covered by upstream security advisories. A 1.30.1 overlay is staged under
`migrations/ax41/staged/stack-upgrade/cloudnative-pg-operator-1.30.1/`, but
the upstream image itself has separate scan findings and must not be activated
as-is. Before choosing a fixed operator image, retain a fresh full scan,
resolve its runtime findings, test the operator and instance-manager upgrade
with the exact CRDs and PostgreSQL 17 databases in isolation, and verify
backup/restore and write-aware rollback. The current shared operator overlay
is still at 1.29.1. Activate DEV only through a reviewed GitOps source change
after the same lesson-admission and database safety gates; production remains
on its existing release until its current release gates pass.
The prepared `playsay-cnpg-image` job builds the pinned security rebuild from
exact infra and platform branch heads, captures its module graph and binary
hashes, and scans the archive before optional image-only publication. It has
no GitOps or deployment stage; a successful image scan alone does not validate
an operator upgrade. Its scanned candidate has been published; isolated
upgrade, recovery and lesson tests remain necessary before activation.
The published operator image is private. On 2026-11-04 the DEV
`ghcr-pull-secret` was absent from `cnpg-system` and `playsay-data`.
Before using it, prepare and verify scoped pull credentials for the operator
and for any database pods that must pull the instance-manager image; do not
assume the `playsay-dev` namespace secret is available elsewhere.

The DEV stack hotfix uses PostgreSQL `17.11-system-trixie` for the
application and Keycloak CNPG clusters and LiveKit `v1.13.11`, together with
the platform Java/Spring, React/Vite and LiveKit client upgrades. Before any
future delivery, refresh the live revisions and lesson activity, run the
candidate-specific CI/security gates, and verify a protected fresh backup of
the `playsay`, `keyboard`, `worksheet_import` and Keycloak databases,
including checksum, archive catalog and an isolated restore. A previous
backup or a healthy rollout is not a restore test. Use the current DEV
lesson-admission and drain procedures before an interrupting change; monitor
the direct and RF routes, collaboration and real media independently.

Do not replace the shared DEV API with this production-based candidate: DEV
has canonical game-library references and the older reader is incompatible
with that migration's recovery rule below. Closing admission does not remove
that incompatibility. Test the candidate against an isolated compatible data
set and route before considering production promotion. The production-based
candidate does not enforce DEV's game-maintenance admission flag; use the
applicable production lesson-safe admission and drain procedure.

The prepared platform candidate also moves the web and keyboard images to
nginx 1.30.6 and the game adapter to Node 26 Alpine with Chromium; the Node
service runtimes omit unused npm. Alpine security updates are resolved during
the image build. Before publication or deployment, scan and retain the exact
CI-built image digests and full reports; the local scans are not a clearance
for later builds. The original generic Kaniko helper pushed images before any
final-image vulnerability scan and then updated environment references; that
baseline did not satisfy this pre-publication gate. A replacement has been
prepared and tested locally: module jobs on `security-check/` branches build
and scan only, without publication, migration or GitOps updates; deployable
jobs scan the unpublished archive and verify the published digest before
continuing. On the exact `codex/hotfix-stack-upgrade-20261103` and
`codex/stack-upgrade-prod-candidate-20261104` branches the application jobs
scan and publish only: they skip database migration, GitOps updates and
deployment. These branches are not production release branches.
Deploy reviewed exact image digests through DEV GitOps only after the full
candidate and delivery gates pass. Preserve the game
adapter's non-root identity, read-only
root filesystem and `/tmp/playsay` writable mount, and exercise its token,
image optimization and real Chromium validation on DEV. Verify web and
keyboard API routing, WebSocket upgrades and module-worker MIME through the
deployed images. Roll these stateless workloads back through reviewed GitOps
image references after draining users, without reverting database state.

The reviewed `scripts/backup-dev-databases.sh` runs only on `playsay-dev` and
refuses an unconverged Keycloak workload or an unrecognised JDBC endpoint. It
backs up the three application databases and whichever reviewed Keycloak
database is actually active, validates the archive catalogs and checksums,
and marks unfinished output `INCOMPLETE.txt`. Run it as root from a reviewed
copy on the DEV guest. A successful archive check still requires the separate
isolated restore; it does not include object storage.

The production counterpart, `scripts/backup-prod-databases.sh`, runs only on
`playsay-prod` and applies the same source-selection checks for the reviewed
Bitnami and CNPG identity endpoints. It writes four protected archives under
`/var/backups/playsay`, verifies their checksums and archive catalogs, and
retains an `INCOMPLETE.txt` marker on failure. Run it from the reviewed release
source on the production guest; do not copy database contents or credentials
to CI or the workstation. A successful archive check does not prove a restore:
perform the separately isolated restore and verify the result before a
database-backed production rollout. The backups do not cover object storage.
`scripts/verify-prod-backup-restore.sh` accepts only a complete protected production
stack-upgrade backup. It selects the active reviewed Bitnami identity source or
the authoritative `keycloak-postgres-prod-import` CNPG primary from Keycloak's JDBC
endpoint, rejecting unknown endpoints. It restores all four dumps in a bounded,
task-owned temporary pod using the pinned PostgreSQL 17.11 image; PostgreSQL listens only on a local
Unix socket. It verifies copy checksums and compares restored table counts to
the active source, discards row-bearing restore error details, then deletes only its
labelled temporary pod. It does not verify
the separate PostgreSQL 17.11 identity import or write-aware rollback.

The former DEV Keycloak database is a separate Bitnami PostgreSQL 17.4
workload. The DEV `keycloak-postgres-upgrade` ArgoCD application imported it
into a new CNPG PostgreSQL 17.11 cluster; DEV Keycloak now uses the new
cluster. The old workload, PVC and secret are retained as a stale safety
copy after the new database began receiving writes. The actual import, data
comparison, session checks and backup evidence are recorded in the DEV rollout
evidence. The legacy image has no maintained 17.11 tag.

For any future equivalent identity import, before a separately reviewed GitOps commit,
complete the candidate security and backup/restore gates, close DEV lesson admission, drain
issued credentials and connections, scale DEV Keycloak to zero through a
separate GitOps change, confirm no other source database writers, and refresh
the protected four-database backup and isolated restore. The import reads the
old `keycloak-postgresql` service and its existing superuser secret; a
DEV-scoped SealedSecret supplies a copy of the unchanged application password
to CNPG. Confirm the resulting secret matches the existing password without
printing either value. Wait for the new cluster to be healthy and compare
source/target schema and aggregate identity/session counts while Keycloak
remains stopped. Only then switch the Keycloak JDBC host to
`keycloak-postgres-upgrade-rw`, retaining its existing password secret, and
restore its replica through GitOps. Verify native DEV login, existing-session
refresh, lesson access, provider behavior, data and both routes before
reopening lesson admission. Keep the old PostgreSQL workload, PVC and secret;
do not prune the new cluster or its credential.

Before the JDBC switch, reverting the staged import and restoring the old
replica is a rollback because the old source remains authoritative. Once the
new database receives writes, the old database is a stale safety copy:
switching back to it loses later identity/session changes. Recovery then
requires a reviewed, write-preserving migration or restore and a fresh
backup. Future Keycloak backups must target the active JDBC host, not assume
that the retained Bitnami pod is authoritative. Roll back LiveKit and
application images through GitOps after draining users. Do not assume that
merely reverting a PostgreSQL image is a tested database rollback.
Production promotion requires the owner's explicit command and its own
current release, security, backup, schema and lesson-safe gates. The command
was received on 2026-11-04; the remaining gates are not yet complete.
The initial preparation is recorded in [DEV stack-upgrade preparation](../migrations/ax41/evidence/20261103-stack-upgrade-dev.md).

The staged `keycloak-postgres-prod-import` chart does not create any resources
by default and is not an ArgoCD application. Its source uses the production
`bn_keycloak` database owner and the existing `keycloak-postgresql` password
key; the production Secret does not contain the DEV import's
`postgres-password` key. Before use, verify all source ownership and dump
permissions, test a representative offline import and restore, generate the
target basic-auth SealedSecret with the production controller, and verify its
decrypted values against the production source without printing credentials.
The 20Gi target also needs fresh capacity confirmation. Do not enable or sync
this chart until candidate security, admission/drain, zero-writer, protected
backup/restore and write-aware rollback gates pass. Any source write after the
offline import starts is absent from the imported snapshot.


### Release25 current-process activity after guarded restarts

The initial admission still requires the complete ten-minute zero/fresh history.
After a guarded LiveKit/collaboration replacement, retired metric label sets
must not masquerade as a current unhealthy process. This candidate's retained
activity script allows source continuity only for its exact reviewed image,
a Synced/Healthy .25 Application and exactly one ready running pod with zero
container restarts. It retains zero across all observed ten-minute history,
at least eighteen aggregate samples, fresh current-source age and the
independent installed reader's healthy/fresh all-zero actual counters and
known schedule. Every sync still takes two fresh observations. Other images,
unhealthy/duplicate/restarted pods or missing/stale actual data fail closed.
Raw retired-series ages are retained alongside the current-source proof;
no metric, counter, installed reader or schedule is changed.

The corrected sourcea030 collaboration image from native build74 is also an
exact reviewed candidate source (`sha256:60f457b06919bcca2f22678dd1556c85a3cd6b37bd122e7a05444ddadf55de2a`).
The retained process predicate names both original and corrected digests; no
other image qualifies. Its retained test exercises three reviewed sources and
eight denials, including unknown image, wrong release, duplicate pod, restart,
unready state, stale deployment generation and DEV. All other history, current
freshness, installed-reader and lesson-window checks remain identical.

### One-time release25 native build resume

For this exact source4848 candidate, the recorded Jenkins Replay verifies all
fourteen explicitly named completed native module builds through waitForBuild,
including SUCCESS and their recorded branch/source, before omitting duplicate
launches. It retains all fourteen targets and the original full finalizer.
The reviewed patch, script hash, failed/superseded runs and actual image matrix
belong to the release25 production evidence. This does not change normal
retry behavior or waive a test, security, archive, image or promotion gate.

### Full image finding triage before release readiness

The automatic image severity threshold is not the complete release decision.
Review every retained full report for findings with a recorded compatible fix,
including Medium/Low entries, before treating the source as promotion-ready.
Apply the exact outside-server-runtime policy and unexpired owner scope; otherwise
remediate the compatible finding and scan the new exact image. A High/Critical
pass must never be described as a clean full report. Retain superseded image
provenance and label it ineligible when a known compatible fix remains.

### Authorized production stack release 01.007.25 — accepted; procedure retained

The owner authorized this candidate's production delivery, accepted the exact
retained PostgreSQL/Keycloak image findings and granted a one-time exception
for stage acceptance, with acceptance immediately after rollout. See the
[scoped approval](../migrations/ax41/evidence/20261104-stack-upgrade-production-risk-acceptance.md).
The accepted numeric platform source is `a030e7d54644eb4ce532961f101a5790ecf75c8d`, with native dispatcher125 and ready infra `061e8e6d2e9761482bb706e633c008c022dc1bc1`. It includes the scoped CI exception, compatible libpcre2 patch and managed Jackson3 Kotlin support; earlier source4848 is superseded.
The release's accepted-dev ancestry anchor is the previously accepted
`e37bb8aa3107c71dd31edfaea8c3735b2025532d`; this is not a claim that the newer
DEV stack tree or its game-library migration is included in this production
candidate. Exact-candidate stage acceptance is covered only by the owner's
one-time exception. Native numeric CI and all other release gates still apply.

Prepare the pinned application PostgreSQL 17.11 and LiveKit production override
on the numeric release. The production identity import uses the separate
`keycloak-postgres-prod-import` cluster, `bn_keycloak` owner and a production-only
sealed copy of the existing password. Keep it inert until Keycloak is stopped
through GitOps, source writers are zero and the current backup/restore and
candidate gates pass. Compare source/target schema and identity/session
aggregates before switching the JDBC host to
`keycloak-postgres-prod-import-rw`, retaining the existing application password
Secret. Run the reviewed `scripts/compare-prod-keycloak-import.py` as Python
on `playsay-prod` before that switch. It refuses an active Keycloak writer,
unknown source/target versions or a mismatched credential. It compares every
public table's rows in memory, schema, full index/constraint definitions,
relation owners, locale, audit configuration and additional role/grant scope.
Only aggregate results and booleans leave the guest. A failed comparison blocks
the JDBC switch. The old Bitnami workload, PVC and Secret must remain available.
Once new writes start, the source is a stale safety copy; do not switch back and
lose those writes. Recover through a reviewed write-preserving path.

`backup-prod-databases.sh` recognizes both reviewed CNPG identity names and
selects the primary from the active JDBC host. It must refuse unknown hosts.
Before reopening normal service, verify the active database, native login,
pre-existing session refresh, provider behavior, both product origins, group
collaboration and media. This section describes the authorized procedure;
the completed result is recorded in [release25 acceptance](../migrations/ax41/evidence/20261104-release-01.007.25-stack-production.md). CloudNativePG
operator 1.30.1 remains staged pending its separate upgrade/recovery validation.

After the PostgreSQL 17.11 restart or the identity cutover, do not repoint the
whole production root to .24: that branch requests the older database image
and old identity host. A stateless recovery restores only the required
`image` and `build` keys from the recorded .24 values in a reviewed GitOps
commit on the active release, with fresh drain and health checks. Retain the
17.11 database specifications, PVCs, Secrets and the currently authoritative
Keycloak JDBC host; retain a stopped old identity source as a safety copy.
Record the actual recovered image/source matrix and the failed promotion
instead of claiming the original candidate remains accepted. A database
recovery needs a separate write-preserving plan and a current protected backup;
the isolated 17.11 restore does not validate an in-place image downgrade.

## Sprint 0 Status

Sprint 0 is complete. This runbook now describes the working dev baseline for Sprint 2.

## Active AX41 Dev/Prod Topology

### Production wide-screen classroom hotfix — 2026-11-24

Release `01.007.29` changes the web image for individual lessons with image materials. The source is `fc58b856e37aafd403791c963368a959446122b9` and ready infra is `ff82513d150b758555eb11af7202814c27f53955`. See [release verification and rollback](../migrations/ax41/evidence/20261124-release-01.007.29-wide-classroom-production.md).

### Adaptive group lesson cameras — 2026-11-24

Release `01.007.30` changes the web image for group lesson cameras. The source is `871be4c203fca4a78290993b661738bbaf519e27` and ready infra is `8fc9595e7cf78c26a84f6563365bc214a76bb9e8`. See [release verification and rollback](../migrations/ax41/evidence/20261124-release-01.007.30-group-video-production.md).

### Vocabulary start hotfix — 2026-12-29

Release `01.008.18` is the production baseline. Opening the dictionary or starting a practice no longer fails when another request prepares the same new words. Platform `5b9b7f09` and infra `416cde6d` are the release heads. Only vocabulary-service changed, without a migration. A signed-in practice on production is not verified yet. See the [production checks, limits and rollback](../migrations/ax41/evidence/20261229-release-01.008.18-vocabulary-start.md).

### Email code recovery hotfix — 2026-12-29

The preceding release `01.008.17` changes email codes. A mistyped email code no longer ends a password reset or lesson entry: the page names the reason, keeps the code usable within its limits and confirms success. Platform `5d2bd73d` and infra `1aaeee03` are the release heads. Only api-gateway, registration-service and web-app changed, without a migration. Neither scenario has been repeated on production with a real mailbox yet. See the [production checks, limits and rollback](../migrations/ax41/evidence/20261229-release-01.008.17-email-code-recovery.md).

### Vocabulary practice hotfix — 2026-12-29

Release `01.008.16` reworks vocabulary practice: new words appear in every session, intervals follow `adaptive-v2`, and answers are checked less strictly. Platform `ff795dcc` and infra `d2c77bda` are the release heads. Only vocabulary-service, web-app and keyboard-app changed, without a migration. A signed-in practice on production is not verified yet. See the [production checks, limits and rollback](../migrations/ax41/evidence/20261229-release-01.008.16-vocabulary-practice.md).

### Homework evidence hotfix — 2026-12-22

The preceding release `01.008.15` lets a visitor without an account ask to join an open lesson by its link and gives an admitted guest the material, games and board of that lesson. Platform `8a180323` and infra `ba898221` are the release heads. Only api-gateway and web-app changed, with one additive gateway migration. The guest path in a live production lesson is not verified yet. See the [production checks, limits and rollback](../migrations/ax41/evidence/20261224-release-01.008.15-lesson-link-guest-request.md).

Release `01.008.14` before it adds homework attempt evidence, the teacher review queue, the progress view and the first AI check, which is on. Platform `8d362593` and infra `20830c53` are the release heads. Only api-gateway and web-app changed, with one additive gateway migration. See the [production checks, limits and rollback](../migrations/ax41/evidence/20261222-release-01.008.14-homework-evidence.md).

### Dictionary and AI model hotfix — 2026-12-21

Release `01.008.13` aligns the model and reasoning settings for vocabulary, materials and HTML games across DEV and PROD. New illustrations use Flare low. Platform `46c6097a` and infra `478a01d7` are the reviewed release heads. The candidate builds 13 images. Only 12 are deployed in production, where payment remains disabled. Check the named Keycloak container and OIDC before continuing with the other servers and clients. See the [production checks, limits and rollback](../migrations/ax41/evidence/20261221-release-01.008.13-ai.md).

### Chrome debugging banner notice for shared external activities — 2026-12-16

Release `01.008.12` changes only the web image. On the extension-click step the teacher's lesson page explains Chrome's "started debugging this browser" banner and asks not to press Cancel, which would take control away from participants. The source is `98f3f8db467df11cf3b1f0f54d18be5d64dbd09b` and ready infra is `d86a863d87746f9fa8b4686f1468b4bfd755af24`. A live extension check on the production origins is pending. See the [production verification and rollback](../migrations/ax41/evidence/20261216-release-01.008.12-external-activity-debugger-notice.md).

### Teacher audio for shared external activities — 2026-12-15

Release `01.008.11` changes only the web image. The teacher now hears the audio of a shared external activity: Chrome tab capture silences the captured tab, so the lesson page plays the captured track locally. The source is `b614f0aa66ea8dd68bfa8e97d981d57e3f72fa67` and ready infra is `bd6707c390d921304ad93704d4fd116d9f903b14`. The extension canary on both production origins is pending. See the [production verification and rollback](../migrations/ax41/evidence/20261215-release-01.008.11-external-activity-teacher-audio.md).

### Classroom camera column — 2026-12-11

Release `01.008.10` changes only the web image. Individual lessons keep both desktop cameras stacked beside the inline vocabulary. Group teacher columns stack full-width cameras before placing the rest side by side. The source is `dfcc7fcce47a3437ae0dd5e25690aabc9c91bbed` and ready infra is `c5a70ccac40cbc4b137a4d3bb446b3435a8796e8`. An authenticated production lesson is not verified. See the [production verification and rollback](../migrations/ax41/evidence/20261211-release-01.008.10-classroom-camera-column.md).

### Shared external activities — 2026-12-10

Release `01.008.09` updates the web and collaboration images for shared external activities and reconnects lesson documents after an API outage. The game adapter and keyboard frontend were rebuilt from unchanged source. The material catalog is not included. Teachers need extension `0.1.11`. The live lesson check on both production origins is pending. See the [production verification and rollback](../migrations/ax41/evidence/20261210-release-01.008.09-external-activities.md).

### Classroom image fit and inline lesson vocabulary — 2026-12-02

Release `01.008.02` updates the api-gateway, vocabulary-service, web and keyboard images:
- classroom image fitting;
- page list in the lesson panel;
- inline lesson vocabulary under the cameras;
- lesson-scoped translation edits.

There is no schema change. See the [production verification, timing and rollback](../migrations/ax41/evidence/20261202-release-01.008.02-classroom-image-fit-vocabulary.md).

Infrastructure hotfix `01.008.03` promoted the production root and API gateway to correct user-deletion routing. The application image and the other 18 Argo CD applications remain on the `01.008.02` release. See the [rollout and cleanup verification](../migrations/ax41/evidence/20261202-release-01.008.03-user-deletion-routing.md).

### Classroom game synchronization and material sizing — 2026-11-29

Release `01.008.01` updates the web image for shared game moves, desktop game height and width-based worksheet image sizing. The ordinary collaboration socket carries production game moves through the existing regional proxy. See the [production verification and rollback](../migrations/ax41/evidence/20261129-release-01.008.01-classroom-game-sync.md).

### Responsive classroom image layout — 2026-11-25

Release `01.008.00` migrated existing HTML games into the library and enabled production game writes and whiteboards. Keep compatible readers for pinned revisions during recovery. See the [production cutover, data checks and recovery boundary](../migrations/ax41/evidence/20261126-release-01.008.00.md).

Release `01.007.31` changes the web image for classroom image layout. The source is `37aebdb135e5d5e6e00f0b842bc285e86abf72c4` and ready infra is `a564ae8da476856507266b5059bad425c4f9e985`. See [release verification and rollback](../migrations/ax41/evidence/20261125-release-01.007.31-classroom-image-production.md).

### Production group lesson video hotfix — 2026-11-24

Production runs `release/01.007.28`, platform `34592586d87981bb1c4a40150e0959edac02b56c`, ready infra `a989d40efd609e83967ed3acb3ebe5d525cc27d8`. Only the production web image changed. All 20 production Argo applications reached Synced/Healthy. The installed DEV classroom passed the three-session group media check. Production public route and immutable-image checks, database and activity gates are recorded in the [release evidence](../migrations/ax41/evidence/20261124-release-01.007.28-group-lesson-video-production.md).

### Production tablet-video hotfix — 2026-11-06

The preceding tablet-video release was `release/01.007.27`, platform `702e101e16c151a91f972746cb367bf8d2988616`, ready infra `2bf734b58c41617c41df1cacad52308cbf3b5d13`. Only the web image changed; all 20 production Argo applications were Synced/Healthy after rollout. A direct DEV lesson using existing demo identities passed tablet-layout and synthetic-media checks; production checks were unauthenticated and created no test users or lessons, per owner instruction. Physical iPad, native iOS Safari, real cameras/audio, authenticated production lesson and regional last-mile acceptance remain unverified. Fresh protected backup/restore, seven schema status checks, scoped activity evidence, exact image scan, public-route checks and the transient DNS observations are recorded in [production evidence](../migrations/ax41/evidence/20261106-release-01.007.27-tablet-floating-video-production.md). Both release heads were verified as ancestors of their remote `develop` branches: platform `702e101e` in `39852bb8` and infra `2bf734b5` in `1b2e967a`; the infra merge retained the current DEV configuration.

### Production lesson-extension hotfix — 2026-11-05

The preceding production release was `release/01.007.26`, platform `0711a4cbd5beaf447cb7d9890bbd8d855a3a41b3`, ready infra `1e16bd1a84dfad251e8d819112c8c8e1d2b681a9`. Only the web image changed; all 20 Argo applications were Synced/Healthy at acceptance. Both public origins passed authenticated teacher/student extension and synthetic media checks; an additional direct-origin run continued beyond the old cutoff. Protected backup/restore, seven schema checks, activity gates, security scope and cleanup are recorded in [production evidence](../migrations/ax41/evidence/20261105-release-01.007.26-lesson-extension-production.md). Exact incident attribution and physical-device/real-last-mile acceptance remained unverified.

Prior accepted production runtime before the lesson-extension hotfix was `release/01.007.25`, platform `a030e7d54644eb4ce532961f101a5790ecf75c8d`, ready infra `061e8e6d2e9761482bb706e633c008c022dc1bc1`. All20 Argo applications were Synced/Healthy;13 active native digests,8 Java25/Boot4.1.2 runtimes, both PostgreSQL17.11 clusters and both-origin classroom/RF TURN acceptance were verified. Four protected backup/restores and seven zero-pending schema checks passed. Key anonymous local completion passed, but server persistence remains unverified against the pre-existing empty catalog. Operator1.30.1 remains staged. The old identity database is STALE: never roll JDBC back after new writes. See [release25 acceptance and recovery boundaries](../migrations/ax41/evidence/20261104-release-01.007.25-stack-production.md). Release24 evidence below is historical.

RF dev DNS, HTTPS/auth ingress, independent TURN and authenticated central log collection are active. Two-browser synthetic-media verification through RF dev passes camera/audio, collaboration, screen share and reconnect after the scoped dev SNAT and LiveKit uplink fixes. Real RF last-mile without VPN and long-duration acceptance remain open. See [RF dev preparation](rf-dev-preparation.md) for exact refs, evidence, isolation and provider-token requirements. Dev GeoIP and its daily updater are active; production GeoIP was independently enabled after release 01.007.00.

Dev VictoriaLogs uses NodePort 32089, seven-day retention, a 10 GiB PVC, 128 MiB requested/512 MiB maximum memory and 500m CPU maximum. Fluent Bit sends allowlisted records through authenticated dev ingestion; query access remains private. Stop the collector before disabling storage through GitOps and preserve the PVC for incident evidence.

The active topology uses a third `playsay-ci` VM and restores the original domain ownership: `key.honey.school`/`dev.key.honey.school` serve the keyboard trainer, while Keycloak is published at `ops.honey.school/keycloak` and `dev.ops.honey.school/keycloak`. The shared Jenkins controller is rebuilt from Git in `playsay-ci`, is VPN-only at `jenkins.honey.school`, and receives public GitHub events only through restricted routes on `hooks.honey.school`. Jenkins may deploy dev through scoped remote RBAC and must not receive prod kubeconfig. The current status and remaining tasks are in [`../../specs/ax41-ci-migration.md`](../../specs/ax41-ci-migration.md); this supersedes the older instruction to install Jenkins inside `playsay-dev`.

AX41 at `65.109.55.110` serves `honey.school` production from `release/01.007.03`: the Ubuntu 24.04 physical host, healthy mdadm RAID1/ext4, KVM/QEMU/libvirt, OpenTofu, firewall, WireGuard and VPN-only Cockpit baseline are active. The NAT-backed `playsay-prod` (`10.60.0.20`, 8 vCPU/38 GiB), `playsay-dev` (`10.60.0.30`, 2 vCPU/10 GiB) and `playsay-ci` (`10.60.0.40`, 4 vCPU/8 GiB) guests are active and protected by separate OpenTofu states. The 14 declared guest vCPUs moderately overcommit the host's 12 logical CPUs, while fixed guest memory remains 56 GiB and leaves about 6 GiB for the host. Prod/dev run independent k3s, ArgoCD and Sealed Secrets controllers. CI runs only k3s, Sealed Secrets and the Git/JCasC-defined Jenkins controller; it has no product workloads, ArgoCD, Keycloak or MinIO. Production has 19 ArgoCD applications; all are `Synced/Healthy` at the accepted numeric branch. Web, keyboard, API, worksheet import, collaboration signaling, LiveKit signaling, forced TURN, transactional Mailjet email and production monitoring reach AX41. Canonical Keycloak is `ops.*/keycloak`; the explicit `key.*/keycloak` compatibility path remains only until owner-operated login/material acceptance. Both GitHub webhooks use `hooks.honey.school`. Payment remains disabled until independent production credentials are supplied. Release evidence: `migrations/ax41/evidence/20260908-release-01.007.03-jvm-security.md`; prior capacity evidence remains `migrations/ax41/evidence/20260727-release-1.001.08-capacity.md`.

Current accepted production is `release/01.007.03`, with all 19 ArgoCD applications Synced/Healthy. This security release adds retained OWASP Dependency-Check evidence across active JVM build and service modules, upgrades Keycloak to 26.7.3, and carries owner-accepted temporary exceptions for CVE-2026-53914 and CVE-2026-62380 until 2026-10-08 00:00 UTC. Its affected immutable JVM images are built from platform commit `ea2b1c38c2948523990cd0d4c036aeec63625449`; the ready infra candidate is `77f646028e35a119aa5b9f87cbdaba65aaa6fba3`. Verify the live revision before any subsequent delivery.

The full architecture, historical decisions and rollback contract are defined in [hetzner-ax41-dev-prod-plan.md](hetzner-ax41-dev-prod-plan.md), while the current executable checklist is [`../../specs/ax41-ci-migration.md`](../../specs/ax41-ci-migration.md). Mark a task complete only after recording its exact Git revision and non-secret evidence location.

The former VDSina/VPS is deleted. Historical archives, backups and domain records remain historical resources and must not be deleted without explicit approval, but that server must never be contacted, diagnosed, deployed to or offered as rollback. AX41 is the only active platform contour. Agent SSH connects directly to AX41 and uses it as the jump host for NAT-backed guests; WireGuard is for the human operator's protected browser access and split DNS.

The current SSH route from this workstation uses `/Users/evgeniymednov/.ssh/play_and_say_vps_ed25519`. Connect to the physical host directly with `root@65.109.55.110`. Reach every guest through that public jump host as `playsay`: production at `10.60.0.20`, dev at `10.60.0.30`, and CI at `10.60.0.40`. For example, replace `<guest-ip>` below with the required guest address:

```bash
ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 \
  -o IdentitiesOnly=yes \
  -o 'ProxyCommand=ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 -o IdentitiesOnly=yes -W %h:%p root@65.109.55.110' \
  playsay@<guest-ip>
```

Do not activate or require WireGuard for this SSH route. A failed VPN or inactive tunnel is therefore not an SSH diagnostic prerequisite.

The old VPS and AX41 are independent authentication and deployment contours. AX41 dev uses only `dev.*.honey.school` with issuer `https://dev.ops.honey.school/keycloak/realms/playsay`; production uses direct `*.honey.school` origins plus the Russian `online.honeyschool.ru` and `key.honeyschool.ru` proxy aliases, all with the single issuer `https://ops.honey.school/keycloak/realms/playsay`. The two `.ru` aliases belong to the same production `playsay-web` client and are present in its redirect URIs, web origins and post-logout redirects. The old hosts `online.play-and-say.ru` and `key.play-and-say.ru` remain exclusively in the protected `legacy/play-and-say-vps` branches and use `https://ops.play-and-say.ru:18443/keycloak/realms/playsay`. Never add cross-contour redirect URIs, web origins, logout redirects, issuers, JWKS, or ArgoCD target revisions. Legacy Jenkins is manual-only and can build only the legacy branch. The root `play-and-say.ru` site is outside both application-auth changes.

Historical migration note: the old-domain redirect bridge was once hosted on VDSina. That server is now deleted; its historical configuration and rollback copies are not executable current procedures. Never restore the old origin to current Keycloak, CORS or WebSocket allowlists. The only supported rollback target is a reviewed prior release on active AX41.

Legacy Jenkins was reconciled on 2026-08-05 after an agent followed stale local guidance and manually retried current `develop` on the old controller. Erroneous `playsay-api-gateway-develop` build `#87` was aborted; protected infra branch `legacy/play-and-say-vps` at `33d7e9a3a6533be1431a3ba624b10e1d8b3af04` was reapplied with `scripts/configure-jenkins-jobs.sh`. The only enabled jobs are the 13 `playsay-legacy-vps-*` jobs, each hard-pinned to `*/legacy/play-and-say-vps` with an empty trigger set. Every job without that prefix, including `playsay-game-adapter-service-develop`, must remain disabled. Modern retries and Jenkins configuration belong only to the AX41 `playsay-ci` guest; never pass `develop`, feature or release parameters to VDSina Jenkins.

Current API lesson/chat WebSockets are fail-closed through `PLAYSAY_WEBSOCKET_ALLOWED_ORIGIN_PATTERNS`. The api-gateway Helm values must render exactly `https://dev.online.honey.school` for dev and `https://online.honey.school,https://online.honeyschool.ru,https://honeyschool.ru` for production; local chart defaults contain only localhost/127.0.0.1 wildcard ports. Do not add `www.honeyschool.ru`, wildcard domains or `online.play-and-say.ru` to the current chart. This policy change belongs only to AX41/Selectel Honey School contours and must not trigger an old-VPS apply, legacy Jenkins build or legacy branch edit.

### HTML-game upload request limits and recovery

HTML-game uploads have a 20 MiB product limit enforced by api-gateway. Only `POST /api/games`, `POST /api/games/{gameId}/revisions`, `POST /api/materials/{materialId}/assets/html-games` and `POST /api/schedule/lessons/{lessonId}/html-game-page` receive a 21 MiB multipart envelope in the web-app nginx, AX41 edge, and RF edge. Generic `/api`, material create/update, External Activity resolution, URL import, media, identity, hooks, and ops routes retain their previous limits. The application-level oversize response is HTTP `413` with `errorCode=MATERIAL_HTML_GAME_TOO_LARGE`; an HTML response with 413 identifies an nginx envelope rejection and must still settle the browser loading state with localized retry guidance.

Before rollout, render or inspect all three desired-state configurations and verify that `client_max_body_size 21m` occurs only in the four-route regular expression. Run the committed configuration contract test, then validate the web image configuration with `nginx -t` in its image and render both Ansible templates with the normal AX41/RF inventories in check mode. Do not print inventory secrets. In browser Network tools, record only origin, request path class, method, request size, response status/content type, responding layer, and visible result; never retain authorization headers, bodies, material identifiers, or learner content.

The safe dev acceptance order is: deploy api-gateway first, then web-app, then AX41 and RF desired-state changes through Jenkins/ArgoCD/Ansible as already authorized for that release. Test the two supplied sub-20-MiB games in reusable material and live lesson, a synthetic file exactly at 20 MiB, and one byte over. Accepted requests must reach api-gateway; oversize requests must show a recoverable localized banner and leave material/lesson state unchanged. Validate `https://www.liveworksheets.com/worksheet/en/english-second-language-esl/710637` as an External Activity: classification and persistence must succeed without an outbound provider fetch. Do not widen material JSON routes unless sanitized browser evidence separately proves an nginx rejection there.

Rollback in reverse order through GitOps: restore the previous edge/RF templates and web image, then restore api-gateway. Validate rendered nginx before reload and repeat one small rejected/accepted request on dev. Rollback does not delete uploaded assets, materials, lesson state, or External Activity links.

### Image upload request limits and recovery

The gateway accepts JPEG, PNG, WebP or safe SVG material images up to 20 MiB. Only `/api/materials/{materialId}/assets/images`, `/api/materials/{materialId}/image-page` and `/api/schedule/lessons/{lessonId}/image-page` receive a 21 MiB multipart envelope at web nginx, AX41 and RF. Worksheet import separately permits images up to 20 MiB, keeps its 128 MiB total source-content and 64 MiB PDF bounds, and uses a 129 MiB envelope on `/api/worksheet-imports` and both multipart parsers. The photo-draft client accepts a 20 MiB source, compresses it as before, and sends bounded JSON through a 3 MiB envelope on `/api/materials/ai-draft`. Other API and HTML-game limits do not change. On 2026-11-03 at 09:59 Moscow, two RF requests on the live-lesson image route were rejected at the 1 MiB nginx default; each request body was 1,049,799 bytes. A smaller request on the same route succeeded earlier; these records do not establish a shared user or lesson.

Run `python3 -m unittest discover -s scripts/tests -p 'test_image_upload_tasks.py' -v`, `node scripts/test-html-game-upload-limits.mjs`, and `python scripts/test-image-upload-limits.py --platform-dir /path/to/platform --nginx-binary /path/to/nginx` with Jinja2, PyYAML and nginx 1.27. The last test uses synthetic payloads, loopback HTTP and a mock gateway; it does not certify real TLS, gateway authorization, stored images or a live lesson. Syntax-check `dev-image-upload-ax41.yaml`, `dev-image-upload-rf.yaml`, `production-image-upload-ax41.yaml` and `production-image-upload-rf.yaml` with the reviewed inventories. For authorized dev delivery, use the DEV-only AX41 and RF plays with check/diff first. The RF play changes only the marked routes in the existing DEV vhost, preserving unrelated full-template differences and production routes. Test authenticated image uploads, worksheet packets and photo-based drafts on both origins, including valid images at 20 MiB and one byte over. Check packet/PDF and unrelated API/game bounds, resource headroom and absence of new restarts. Record only sizes, route classes, status and outcome; do not retain image content, filenames, IDs, credentials or user data.

The 2026-11-03 full scan found Vert.x 4.5.34 security findings in Keycloak; the actual DEV and PROD server runtimes contain affected JARs. The proposed 4.5.35 family rebuild needs complete fresh security gates, image inventory, native DEV authentication, session and lesson-entry acceptance and a compatible rollback before promotion. Verify the Keycloak image digest and its actual packaged dependencies, preserve its database and sessions, and include Keycloak in the protected backup, schema and lesson-safe checks. A scanner-only change does not remediate the deployed image. See platform `docs/security/keycloak-vertx-2026-11-03.md`.

Delivery requires separate authorization, the normal release/security/backup/schema and lesson-safe gates, and a clean pushed numeric release whose live base and production values are rechecked. Deliver compatible gateway and worksheet images through Jenkins and ArgoCD first, reconcile the reviewed edge routes next, and deliver the accepted web image last. Until the web rollout, its previous 1 MiB ceiling remains in force. For edge delivery use the dedicated `ansible/playbooks/production-image-upload-ax41.yaml` and `scripts/apply-rf-edge-release.sh --check|--apply --image-upload-only`; inspect the check-mode diff before apply. These scoped plays assert the expected production HTTPS blocks, back up the affected file, validate nginx, use its graceful reload handler, and restore the file if validation or activation fails. They do not reconcile other routes, packages or TURN. Ansible check mode does not validate the proposed nginx file; local render/runtime tests and post-change `nginx -t` are both required. Verify both origins with an authorized synthetic lesson and an image exceeding the former 1 MiB envelope; readiness alone is not acceptance.

AX41 stores the DEV and PROD virtual hosts in the same nginx file. The scoped
DEV play retains its existing `HONEY SCHOOL IMAGE UPLOAD ROUTES` marker; the
PROD play uses `HONEY SCHOOL IMAGE UPLOAD ROUTES PROD`. Each play refuses a
marker outside its selected HTTPS server, duplicate or unmatched marker lines,
or an existing image location with an unexpected upstream. Review the
production check-mode diff for a new PROD block and verify that the DEV block
and upstream are unchanged before activation. The RF plays similarly refuse
foreign/duplicate markers and unexpected upstream or TLS server names.

For a reviewed rollback, first restore the previous web image through GitOps, then commit `image_upload_routes_prod_enabled: false` in both AX41 and RF group variables on the numeric release and use the same scoped plays to remove their marked blocks. Restore compatible previous gateway and worksheet images last. The dev edge flag is independent. If a later full template reconciliation has replaced a marked block with an unmarked location, the scoped play refuses to remove it; prepare a separately reviewed scoped reconciliation before proceeding. Validate nginx and the intended routes after rollback. Preserve stored images, materials, lesson state and backups.

Lesson participant links use two fail-closed api-gateway origins: `PLAYSAY_PUBLIC_APP_URL` is `https://online.honey.school` in production, while `PLAYSAY_PUBLIC_APP_RF_URL` is `https://online.honeyschool.ru`; both values are `https://dev.online.honey.school` in dev. Authorized link reads return a 10-character lesson code (Crockford Base32, shown as `XXXXX-XXXXX`, derived by HMAC from the link revision) and server-built `/l/<code>` URLs, with `.ru` as the production copy default and `.school` as the explicit alternative. The code can also be typed on `/l`. Earlier `/l#<alias>` links keep working until their link revision changes; rotating the link invalidates both forms. Compact and legacy start validate the exact request origin before capability lookup, persist it on the bounded browser attempt, and reuse it for the Keycloak callback and continuation. Do not replace either setting with a client-supplied URL or add a legacy application origin.

The compact-link rollout adds nullable `lesson_access_link.alias_hash` and `lesson_entry_attempt.request_origin` columns before the new gateway image. This keeps the previous revision able to write during rollout. The new application fills alias hashes for new links and lazily for an existing active link on the next authorized get/rotate; it never stores the raw alias or requires a blanket link rotation. Run the normal state-based Liquibase convergence/backup/apply gate before syncing the gateway, then verify the Keycloak theme and both callbacks before enabling teacher issuance. Rollback disables issuance and restores the previous browser/application images through GitOps; the additive columns remain.

### Anonymous lesson guests (hotfix 01.008.04)

A person with a lesson link or code can ask to join any open lesson as an anonymous guest unless the teacher closed guest entry for that lesson. This is the default for new and existing lessons, including an individual lesson that already has a student. The teacher admits the guest in the lesson admission panel or inside the classroom. With automatic entry, which is off by default and unavailable for an individual lesson with a student, the gateway admits the guest without teacher confirmation. The explicit refusal is stored in the additive column `lesson.guest_requests_closed`; `guest_access_enabled = false` alone means that the teacher made no choice. Guests sign in to the separate Keycloak realm `playsay-lesson-guest`, which has no passwords, registration, password reset, remember-me, direct grants or offline tokens. Its only browser authenticator is the lesson assertion provider configured with `expectedAccountKind=LESSON_GUEST`. Registration-service creates one guest identity per admitted attempt through the confidential `playsay-guest-admin` client, with the attributes `playsay_account_kind`, `playsay_lesson_id` and `playsay_guest_expires_at` and the realm role `LESSON_GUEST`. The gateway accepts a guest token only from the configured guest issuer, only for the lesson named in the token and only while the guest seat is admitted. Kicking a guest revokes its sessions. Identities of closed lessons are deleted by the gateway cleanup job.

Dev and production each need their own `playsay-lesson-guest` secret with `admin-client-secret` and `provider-token`. Never copy it between environments or print it. Rollout order for an environment:

1. Back up Keycloak and the application database according to the release gates.
2. Deliver the gateway, registration-service, Keycloak and web images through Jenkins/ArgoCD. The Keycloak image must contain the authenticator version that understands `expectedAccountKind`.
3. On the matching guest, create the secret and configure the realm through the guest-local Keycloak NodePort:

```bash
LESSON_GUEST_NAMESPACE=<environment-namespace> ./scripts/provision-lesson-guest-secret.sh
KEYCLOAK_URL=http://127.0.0.1:32084/keycloak \
LESSON_GUEST_NAMESPACE=<environment-namespace> \
LESSON_GUEST_APP_ORIGINS=<application origins, comma-separated> \
LESSON_GUEST_ISSUER=https://<environment-auth-origin>/keycloak/realms/playsay-lesson-guest \
LESSON_GUEST_REDEEM_URL=http://registration-service.<environment-namespace>.svc.cluster.local/api/provider/lesson-auth/assertions/redeem \
./scripts/configure-keycloak-lesson-guest.sh
```

   Both scripts are idempotent. The configurator refuses a guest browser flow that contains anything except the lesson assertion. It adds the Keycloak 26.8 `kc-admin-api` scope to the admin client because Admin REST calls are rejected without it.
4. Restart registration-service so it reads the secret, then set `lessonGuest.issuerUri`/`jwkSetUri` for api-gateway and `registrationService.lessonGuest.issuer` for registration-service through GitOps. An empty issuer keeps guest entry unavailable, which is the production default until production is separately authorized.
5. Expose the realm on the RF edge through `extra_realms` of the matching Keycloak route. The AX41 edge already forwards all of `/keycloak/`.

The web application, AX41 edge and RF edge serve `/l/` without access logging, and the web application answers it with `Referrer-Policy: no-referrer` and `Cache-Control: no-store`. The page removes the code from the address bar immediately. Edge template changes take effect only when the edge plays are applied; until then the code may appear in edge access logs.

Acceptance on an environment starts from the lesson wizard with untouched guest settings, never from a lesson where guest entry was switched on beforehand: create an individual lesson with one student, open its link in a clean browser, enter a name, admit the guest from the classroom and confirm two-way video and the shared material. Readiness, HTTP 200 or a reachable realm do not prove this path. Then check: a lesson created before the release accepts a request through its old link; a lesson with closed guest entry offers no guest entry, also after rescheduling; a group lesson with automatic entry admits a guest without teacher action; the same lesson without automatic entry shows the request to the teacher, who admits the guest; the student of the individual lesson can still join next to the guest; a guest can open only that lesson, cannot read the roster, schedule, chat or profile, and loses access after a kick; ordinary password and passkey login of the main realm is unchanged. Every guest identity created during acceptance must be removed: kick the guest or close the lesson and verify that the gateway cleanup deleted the Keycloak user, or delete it through the guest-admin flow; record only counts, never names or identifiers of real people.

Rollback: clear the guest issuer values through GitOps (guest tokens are then rejected and guest requests answer unavailable), then return images if needed. Images older than the default-request change ignore `guest_requests_closed`: the column stays, and guests admitted only under the new default lose access while students are unaffected. The guest realm, its secret and the additive database columns may stay; delete the realm only after all its identities are gone.

The replacement Jenkins controller is active on dedicated guest `playsay-ci`; it was rebuilt from Git/JCasC without the old controller PVC. Affected-target collaboration delivery and release web/keyboard builds reached GHCR, Git and dev ArgoCD successfully. Its scoped kubeconfig can read rollout state and refresh named dev ArgoCD applications but cannot read dev secrets or access prod. GitHub no longer points at the old controller. Never expose the replacement UI publicly; use the management VPN at `jenkins.honey.school`. Only the exact generic-trigger and dev-ArgoCD webhook endpoints on `hooks.honey.school` are public. Database migrations still require redesign as in-dev Jobs before the temporary no-op capacity compatibility paths are removed.

Authoritative restore capture `playsay-safety-v3-20260720T220404Z` was used to rebuild dev and is documented in `migrations/ax41/evidence/20260720-safety-v3.md`. The newer final source cutoff is `playsay-final-vps-v2-20260721T083819Z`: its encrypted files are outside Git under `/Users/evgeniymednov/Backups/PlayAndSay/ax41-final-vps-20260721`, while the RSA private key is stored separately under `/Users/evgeniymednov/Backups/PlayAndSay/keys`. Transport/payload checksums, local RSA/AES decryption, PostgreSQL 17 source catalogs and both archives passed. Never commit or colocate the private key with an off-host copy of the bundle. Evidence: `migrations/ax41/evidence/20260721-honey-cutover-and-final-backup.md`.

### Shared HTML-game library migration (requires separate delivery authority)

This is a prepared GitOps procedure, not evidence of publication or permission to run it. AX41 remains the only active platform contour. Use the current release, access, security, backup and schema-convergence sections below; the deleted former VDSina server is never a migration source or rollback target. The domain contract is platform `docs/html-game-library.md`.

1. Before publication, integrate/rebase the isolated feature against the then-current authorized platform/infra source, preserving newer lesson-time/auth/recovery/whiteboard/classification contracts. Run fresh full security gates, native DEV, generated contract checks and authenticated teacher/learner acceptance. Promote the additive Liquibase schema and compatible readers/registration bridge before enabling library writes. Deliver collaboration-service and web-app protocol v1 together and refresh lesson clients; mixed versions fail closed for direct shared starts.
2. Inventory in DEV using the bounded application Job: set `games.migration.enabled=true`, `dryRun=true`, a fresh `runId` (lowercase alphanumeric/hyphens, <=32 chars) and the exact immutable api-gateway image digest. Never change job commands or credentials ad hoc. Job reuses deployment service account, environment and secret references but overrides server JVM sizing with its bounded migration heap/metaspace/direct-memory profile; it disables all app schedulers and Liquibase, has restart Never/backoff 0/deadline and bounded resources. It is not selected by the API service. Inspect source counts, READY/CANDIDATE/BLOCKED, missing objects, exact-byte lineage/attribution and cover/adaptation provenance. Keep sanitized aggregate reports; restricted per-record outcome evidence may contain opaque source IDs but never HTML, learner data, tokens or storage credentials.
3. Before a mutating run, verify current PostgreSQL backup and private object-store backup/restore using the normal authorized backup flow. Capture timestamp, exact image/schema versions, source counts and checksums with protected evidence. Measure source HTML/covers/candidates, projected independent copies plus originals, current free storage, configured quota and job memory/time headroom. Retain originals and backups; migration is additive and introduces no object deletion/GC. H2 rehearsal is not proof of PostgreSQL/object-store disaster recovery.
4. In an approved maintenance window, first set `games.writesEnabled=false` while `games.maintenance=false` through GitOps. This stops new uploads/replacements/forks/attach/start and new adaptation/enrichment requests while allowing already queued processing to finish. Drain pending/running/retry processing and review any failures. Next set `games.maintenance=true`, prevent new lesson admission and drain all IN_PROGRESS lessons, including collaboration contexts. Capture active/queued counts. The application independently refuses migration apply if active lessons or processing remain; flags alone do not prove drain.
5. Apply with GitOps values `games.migration.enabled=true`, `dryRun=false`, `drained=true`, `games.writesEnabled=false`, `games.maintenance=true`, immutable digest and a fresh `runId`. Helm refuses an unsafe combination. Watch the bounded Job through the authorized read-only delivery tools. Each source transaction verifies durable HTML/cover bytes before alias/checkpoint commit; UUID keyset batches and retained mapping make restart safe. Conditional material updates refuse a concurrent edit. A timeout/failed Job is not a successful cutover; keep maintenance and writers disabled, diagnose the stable outcome code, then resume with a new runId and the same compatible image. Do not hand-edit SQL/checkpoints/objects.
6. Cutoff success requires zero BLOCKED/unexplained entries and the full final `inventoryVersion=1` reconciliation: every current source has a verified mapping or independent retained candidate, every HTML/cover hash matches, and all effective material references resolve. A source arriving after a partial pass, an invalid candidate lineage, missing object, leftover effective legacy URL or changed checksum prevents completion. Preserve the final aggregate report and normal Job status. No first-page sample or green deployment replaces this gate.
7. Disable the migration Job desired state, keep the compatible schema/readers/aliases, then re-enable maintenance admission and writers in the approved order after authenticated acceptance. Verify both production origins, two teachers, admitted learner, library search beyond page one, editor/live uploads, material copy/homework/review, no-material SHARED launch, preview/minimize/stop/relaunch/reconnect and old references. Verify actual media separately. Development integration/merge-back and archive require their own runbook evidence and authorization.

Recovery is reader-compatible: set writesEnabled=false and keep new readers/schema/aliases/objects/checkpoints/progress. Maintain maintenance=true only as needed to drain; never downgrade to a pre-canonical-reference reader after new references exist. Resume or deliver a forward fix through GitOps. Do not drop new tables, reverse-convert documents, delete originals or expose the private bucket. Restoring backups is a separately authorized coordinated DB/object recovery, not a routine feature toggle. Preserve any writes after the backup cutoff before considering a restore. The old generic HTML-upload rollback paragraph above does not authorize rolling this migration back to an incompatible gateway/web image.

Local preparation checks: `node scripts/test-html-game-upload-limits.mjs`, `node scripts/test-game-library-migration.mjs`, `helm lint helm-charts/api-gateway`; platform backend/renderer/browser evidence is in `docs/testing/evidence/2026-10-16-shared-html-game-library-local.md`. No remote migration or production acceptance is implied by those results.

### Worksheet import enablement

Production 01.008.08 runs worksheet analysis with `gpt-6.1-terra` at low reasoning effort, a 120-second timeout and a daily budget of 32 provider requests including packet reconciliation and retries. A synthetic JPEG passed both analysis phases in 36.62 seconds. Owner confirmation was idempotent, the original 15,796-byte page image was readable and a different learner received 404. Independent GitOps activation enables the adult tutor on `gpt-live-1.1` with `gpt-6-luna` assessment. The production adult call returned one assessment and 15 active seconds. The synthetic 12-year-old account was refused before a provider connection. The under-18 policy, safety and ZDR revisions remain empty pending verified school approvals.

В хотфиксе 01.008.08 сначала доставьте совместимые образы с закрытым входом импорта на gateway, анализатором `stub` и отключённым OpenAI у тьютора. После синхронизации убедитесь, что записей импорта в состоянии ANALYZING нет. Отдельным коммитом включите `analysis.provider=openai` с пределом 32 попытки за сутки UTC. Проверьте разрешённый синтетический импорт через внутренний сервис, затем откройте `worksheetImport.enabled` на gateway. При откате сначала закройте вход, дождитесь завершения текущего анализа, переключите провайдер на `stub` и откройте ручной импорт. Черновики и вложения сохраняются.

Для голоса отдельным коммитом включите `openai.enabled` у ai-tutor-service. До подтверждения ZDR и родительских согласий для PROD оставьте три ревизии детского допуска пустыми и порог ZDR равным 18. Проверьте эти значения в отрендеренном Deployment и после rollout. Для остановки новых звонков задайте одновременно `openai.enabled=false` и `openai.drainExistingSessions=true`. После закрытия активных сессий снимите `drainExistingSessions`. Статус разговора проверяйте по агрегатам без аудио и расшифровок.

Для релиза с Terra low проверьте миграцию `2026-12-03-001-worksheet-analysis-budget` в базе worksheet_import через штатный bounded Job. Перед вызовами задайте дневной лимит `analysis.maxRequestsPerDay` для окружения. Каждая страница, согласование и повторы резервируются до внешнего запроса. Ноль переводит обработку на ручной путь. Сравнивайте сумму входных/выходных токенов и количество attempts/denials по фазам без идентификаторов и содержимого работ. До включения в PROD закройте создание новых сессий на gateway и проверьте один синтетический пакет через сервис. После открытия учителем проверьте повторное подтверждение одного приватного черновика. Для восстановления закройте новые сессии, верните анализатор в stub, дождитесь завершения работ и проверьте ручной путь.

`worksheet-import-service` is internal and ClusterIP-only. The chart defaults and a newly provisioned environment remain disabled-safe, but production `release/01.005.00` has both service and gateway flags enabled with `analysis.provider=stub`. Production owns a separate `worksheet_import_app` login and retained `worksheet_import` database, environment-local runtime/migration and service-token secrets, and the private `playsay-worksheet-staging` bucket with a restricted identity and no anonymous policy. Before enabling another environment, provision those resources and run the service Liquibase migration through the approved bounded migration Job. Never reuse gateway database credentials or MinIO root credentials.

For dev, provision without printing secret values:

```bash
./scripts/sync-worksheet-import-db-secret.sh
./scripts/provision-worksheet-import-secrets.sh
```

The database helper keeps the CloudNativePG password source in `playsay-data/playsay-postgres-worksheet-import` and produces the runtime/migration shape as `playsay-worksheet-import-db` in `playsay-dev` and `jenkins`. The staging helper uses the existing MinIO root Secret only inside a short-lived provisioning pod, creates a dedicated restricted user and bucket policy, and copies only `playsay-worksheet-import-storage` into the application namespace. Inspect Secret metadata and bucket policy, never their values, before enabling the chart.

Enable and verify in this order: database/role and bucket policy, worksheet service migration, worksheet service flag/rollout, internal health and authorized preview checks, then the gateway flag. Production was enabled only after synthetic JPEG/PDF review and idempotent materialization passed in dev and again inside production. Roll back by disabling the gateway first and then the service; do not delete staging objects, the database, or material source attachments during rollback. TTL cleanup must continue until abandoned sessions expire. Restore a logical backup only after a separately approved incompatible-schema or data-recovery decision.

Safe diagnostics are session status counts, page/source counts, job lease age, raster/analysis durations, retry/failure class, blocker counts and cleanup age. Do not print or query source bytes, OCR text, prompts, answers, correct options, flashcard backs, object keys, access credentials or learner responses. A growing oldest-lease age indicates a stuck worker; a growing oldest-staging age indicates cleanup failure. Provider failure is not an availability incident while manual continuation succeeds.

The shared DEV and PROD worksheet profile uses `gpt-6.1-terra`, reasoning effort `low`, and a bounded `PT120S` timeout per page or packet request. This leaves headroom for structured vision output while remaining below the five-minute worker lease; keep production on the disabled stub baseline until its own reviewed enablement.

## Production 100-Lesson Capacity Profile

The committed desired state supports a capacity gate for 100 simultaneous individual lessons (200 bidirectional 720p/30fps participants, 30% TURN), but it is not certified until the maintenance-window test in `docs/capacity-100-lessons.md` passes. Single-node prod has no HA; LiveKit/coturn rollout disconnects active media.

The production source-of-truth ranges are LiveKit UDP `50000:50511`, coturn relay UDP `49152:49999`, TURN `3478` TCP/UDP and LiveKit fallback `7881` TCP. Dev has a disjoint contour on the same public AX41 address: LiveKit UDP `51000:51049`, coturn relay UDP `50600:50999`, TURN `3479` TCP/UDP and LiveKit fallback `7882` TCP. They must match `ansible/group_vars/ax41_hosts.yaml`, `ansible/group_vars/ax41_guests.yaml`, the dev overrides in the ignored inventory copied from `hosts.yaml.example`, AX41 UFW/DNAT/libvirt hook and the corresponding LiveKit values file. The host reserves `3478-3479,7881-7882,49152-51049`; each guest reserves only its own contour. Both realtime guests apply 16 MiB UDP buffer maxima and backlog `10000`; the host applies conntrack `524288`. Prod/dev/CI libvirt CPU shares are `2048/512/512`. AX41 DNAT is reconciled by `playsay-livekit-nat.service`, not appended by UFW: the oneshot removes historical/current duplicates before installing exactly one rule per required port. After every firewall apply, verify `iptables-save -t nat` contains one copy of every prod and dev DNAT rule and none of the former `49160:49200` or `50000:50020` ranges.

`playsay-livekit-nat.service` is coupled to `libvirtd.service` and must reconcile both DNAT and `LIBVIRT_FWI` after every libvirt restart. The reconciler waits until the required rules pass two consecutive checks above the blanket `virbr60` reject boundary. Diagnose a lesson stuck at `Connecting`/`Disconnected` with `sudo /usr/local/sbin/playsay-validate-livekit-firewall`, `sudo systemctl status playsay-livekit-nat.service` and an external TCP probe of `65.109.55.110:3478` and `:7881`; pod/HTTP health alone does not validate ICE. The supported recovery is `sudo systemctl restart playsay-livekit-nat.service`, followed by the validator and external probes. Do not restart k3s, LiveKit or coturn for this firewall-ordering symptom. On 2026-08-24 this procedure recovered production after the 2026-08-20 unattended libvirt package restart had rebuilt `LIBVIRT_FWI` with the custom realtime rules below its reject rule.

Before rollout:

```bash
cd /Users/evgeniymednov/Documents/Projects/Play\&Say/playsay-infra
scripts/validate-100-lesson-capacity.sh
cd ansible
ansible-playbook --syntax-check playbooks/ax41-host.yaml
ansible-playbook --syntax-check playbooks/ax41-guests.yaml
```

Apply in this order during a window with zero active lessons:

1. Run AX41 host Ansible in check mode, review widened firewall/DNAT, sysctl and CPU-share changes, then apply.
2. Run AX41 guests Ansible in check mode, then apply only after confirming coturn restart is acceptable.
3. Promote/sync the release containing LiveKit, collaboration, JVM resource and prod monitoring changes.
4. Verify LiveKit config/ranges, pod requests/limits, coturn listeners, sysctl values, monitoring targets and alerts.
5. Execute and archive the capacity gate. Do not label the target supported merely because manifests render.

Do not narrow UDP ranges while ICE/TURN allocations exist. If sustained LiveKit CPU or NIC exceeds the acceptance limit, stop the gate and plan a dedicated 10 Gbit/s media node rather than raising AX41 limits.

AX41 host automation is run from the `playsay-infra/ansible` directory so its configured role path is applied:

```bash
ansible-playbook \
  -i inventories/hetzner-ax41/hosts.yaml \
  playbooks/ax41-host.yaml
```

On 2026-07-20 Ubuntu was updated to kernel `6.8.0-136-generic`; the corrected reboot gate restored RAID, SSH, libvirt, WireGuard, UFW and VPN-only Cockpit automatically. Cockpit uses the `playsay-cockpit-vpn.service` late starter so its address-bound socket starts only after `wg0`; do not directly add an `After=wg-quick@wg0` dependency to `cockpit.socket`, because socket units are ordered before `sockets.target` and that creates a boot ordering cycle. The final complete Ansible run reported `changed=0`. RAID/SMART, firewall, reboot and VPN evidence is recorded at `migrations/ax41/evidence/20260720-ax41-host-vpn.md`.

The MacBook and phone WireGuard profiles are stored outside Git at `/Users/evgeniymednov/Backups/PlayAndSay/wireguard/macbook.conf` and `phone.conf`. Import each profile into a WireGuard-compatible client and activate it; gray/private client IP addresses are expected because `PersistentKeepalive=25` lets both clients initiate the tunnel to public endpoint `65.109.55.110:51820`. After activation, open `https://10.250.0.1:9090`, sign in as `playsay`, and retrieve its generated password from the macOS Keychain item `PlayAndSay AX41 Cockpit`. The Cockpit certificate is initially self-signed. Confirm a server-side handshake for both peers before disabling public SSH. Do not publish port 9090 in DNS or the public firewall.

### WireGuard split DNS

AX41 runs the dedicated hardened `playsay-wireguard-dns.service` process from the existing `dnsmasq-base` package only on the management address `10.250.0.1:53`; it does not replace the host resolver or libvirt's per-network dnsmasq processes. UFW already trusts authenticated input on `wg0`, while no DNS socket is allowed on a public or wildcard address. The exact private records `ops.honey.school`, `dev.ops.honey.school` and `jenkins.honey.school` resolve to `10.250.0.1` so their normal HTTPS URLs traverse WireGuard. Public application names and `hooks.honey.school` are intentionally excluded. Every other query is forwarded to the declared public resolvers, so the VPN can be the client's only DNS server without changing public product resolution.

Validate and apply the server before changing any client profile:

```bash
./scripts/validate-wireguard-split-dns.sh
cd ansible
ansible-playbook \
  -i inventories/hetzner-ax41/hosts.yaml \
  playbooks/ax41-host.yaml \
  --check --diff --tags wireguard-dns
ansible-playbook \
  -i inventories/hetzner-ax41/hosts.yaml \
  playbooks/ax41-host.yaml \
  --tags wireguard-dns
dig +short @10.250.0.1 ops.honey.school A
dig +short @10.250.0.1 dev.ops.honey.school A
dig +short @10.250.0.1 jenkins.honey.school A
dig +short @10.250.0.1 honey.school A
```

The first three queries must return only `10.250.0.1`; the public query must return a different non-empty address. Verify `ss -lntup 'sport = :53'` on AX41 contains only `10.250.0.1:53` for DNS. Then, and only then, change `DNS = 1.1.1.1` to `DNS = 10.250.0.1` in each protected profile under `/Users/evgeniymednov/Backups/PlayAndSay/wireguard/` and replace the imported tunnel in the WireGuard client without printing or copying its private key.

On a split-tunnel Mac, WireGuard registers its DNS server as a supplemental all-domain resolver alongside the primary network resolver. That can race for names which also exist publicly. Keep the profile DNS entry for tunnel portability, and install the VPN-aware domain-specific macOS resolver while the tunnel is active:

```bash
./scripts/configure-macos-wireguard-split-dns.sh
```

The helper validates the server before invoking `sudo`, then installs the root-owned `school.honey.wireguard-split-dns` LaunchDaemon and its immutable helper under `/usr/local/libexec`. Every five seconds the daemon checks that `10.250.0.1` routes through the MacBook's `10.250.0.2` WireGuard interface. While active, it creates `/etc/resolver/honey.school` with `10.250.0.1` as its only nameserver, so public DNS cannot win a resolver race; dnsmasq answers the three private records and forwards public names. When the tunnel is inactive, it removes that resolver and flushes `mDNSResponder`, restoring the normal public resolver without a manual step. With the tunnel active, `scutil --dns` must show a `honey.school` resolver containing only `10.250.0.1`. Then open the normal URLs:

- `https://jenkins.honey.school/login`;
- `https://ops.honey.school/argocd/` and `https://dev.ops.honey.school/argocd/`;
- `https://ops.honey.school/victoria-metrics/vmui/` and `https://dev.ops.honey.school/victoria-metrics/vmui/`.

Verify fail-closed behavior from both paths: with WireGuard active, the private records must resolve to the management address and the ops pages must open; after turning the tunnel off, the daemon must remove `/etc/resolver/honey.school`, the public Keycloak discovery URL must still resolve and respond normally, and the VPN-only panels must not be reachable through the management address. For Mac rollback, run `./scripts/configure-macos-wireguard-split-dns.sh uninstall`; then restore the client profile DNS to `1.1.1.1`, replace the imported tunnel, and revert/apply the Ansible change.

Branch routing is strict. `playsay-platform-dispatch-webhook` is the only job that owns the Generic Webhook Trigger token; it validates each push payload and forwards it to exactly one internal dispatcher. `playsay-platform-dispatch-develop` accepts only `develop` and aborts its older dispatcher when a newer develop push arrives. `playsay-platform-dispatch-release` accepts only a protected fixed-width branch named `release/NN.NNN.NN`, for example `release/01.002.00`, and serializes release candidates independently of develop. Both internal dispatchers share the global four-agent CI cap. `codex/*`, `feature/*` and `hotfix/*` publish to dev only through direct manual starts of the required module jobs with explicit branch/commit parameters; they have no webhook dispatcher. Tag/delete events are ignored and free-form `release/*` names fail before routing.

Release numbering is product-oriented, not SemVer patch-oriented. `NN` is the major product generation and changes only for a comprehensive product/platform reset. `NNN` is the normal release counter; every ordinary release increments it and resets the fix counter, so the successor of historical `release/1.001.09` is `release/01.002.00`. The final `NN` is only for fixes within the same ordinary release: `release/01.002.00` becomes `release/01.002.01`. A major bump resets the other counters to `001.00`, for example `release/01.042.07` becomes `release/02.001.00`. Calculate the branch instead of editing digits manually:

```bash
cd ../playsay-platform
node scripts/ci/release-version.mjs release/1.001.09 release
node scripts/ci/release-version.mjs release/01.002.00 fix
node scripts/ci/release-version.mjs release/01.042.07 major
```

The commands return `release/01.002.00`, `release/01.002.01`, and `release/02.001.00` respectively. Newly created branches must use exactly two, three and two digits. Existing one-digit-major branches remain valid only as historical production baselines and rollback targets; do not rename or rebuild them.

Affected-target routing is fail-closed and does not use an automatic “build all” fallback. Internal module source and its module Jenkinsfile trigger only that module; OpenAPI contracts add their explicit frontend consumers; shared Kotlin/Gradle affects the eight Kotlin backends; shared frontend workspace files affect web and keyboard. Dispatcher/common CI files run `ci-contracts`, smoke files run `smoke-syntax`, and neither validation builds a product image. Docs run nothing. An unmapped path or invalid Git range stops before downstream jobs and must be fixed in the routing table or retried with an explicit `FORCE_TARGETS`.

For the first push of a numeric release, a zero GitHub `before` is replaced with the platform HEAD of the production branch named in infra `develop` at `argocd-apps/prod/current-release.txt`; the detector compares repository snapshots and does not require the release histories to be ancestors. Failure to resolve that baseline is fatal unless an operator supplies `FORCE_TARGETS`.

Before release module jobs, Jenkins prepares the matching `playsay-infra` release branch once. A new branch starts from current infra `develop`, overlays only the running production `image`/`build` metadata from `current-release.txt`, rewrites every prod ArgoCD `targetRevision`, and writes `argocd-apps/prod/release-candidate.yaml` with `status: building`. An existing incomplete candidate carries its affected targets into the retry. Module jobs then record only their Kaniko-produced immutable `sha256` digests in affected `values-prod.yaml`; immediately before each GitOps update they verify that their source SHA is still the branch HEAD.

An ordinary numeric platform release ends in `.00`: it must contain current `origin/develop` at dispatch. The dispatcher records this SHA as `acceptedDevCommit`, rejects an override naming an older commit, and the finalizer rechecks its ancestry. A nonzero final number is a hotfix: it starts from the current production platform release, and the exact hotfix source HEAD must already be an ancestor of current `origin/develop`; its history after the production base must remain linear, without merging other branches. Review the full production-to-hotfix diff for unrelated cherry-picks. The dispatcher always detects its full change set against current production. The manifest records `releaseKind: hotfix` and `integratedDevCommit` (the exact release source); the finalizer rechecks source integration and fails if the current production release or its platform source has moved. Integration in develop is not evidence of DEV or production acceptance. There is no separate stage environment, and stage acceptance is not a release gate. Use the existing environments for appropriate checks, record material differences and unverified scenarios, and do not create temporary environments or duplicate stacks without explicit instruction. Every candidate still requires its own security scans, acceptance and promotion gates.

After every affected module succeeds, the release finalizer verifies the corresponding release source and develop-integration rule, source HEAD, affected `build.commit` and digests, unchanged image/build metadata for unaffected charts, every prod `targetRevision`, and rendered `repository@sha256` references. A clean finalizer agent registers only the allowlisted dependency repositories declared by production charts (currently Bitnami for Keycloak) before `helm dependency build`; any unknown remote repository fails closed and must be reviewed before it is added. Only then does the finalizer change the manifest to `status: ready`; any failure leaves `building`. Jenkins has no production kubeconfig and cannot sync the prod cluster. An operator may promote only a reviewed numeric infra branch whose ready manifest still matches the platform branch HEAD, then performs the database migration approval, switches/syncs prod ArgoCD, runs production smoke, and only after success updates `argocd-apps/prod/current-release.txt` on `develop`. Never deploy prod directly from `main`, `develop`, a free-form release name or `hotfix/*`; publish a hotfix through a new numeric release branch.

Database migration approval is state-based, not Git-diff-based. From an exact checkout of the numeric platform release, expose the `playsay-prod` guest's `kubectl` as a local executable and run `scripts/ci/check-production-schema-convergence.sh release/NN.NNN.NN`. The checker reads `scripts/ci/production-database-workloads.json`, runs each enabled workload's exact candidate changelog in a bounded status-only Job, and fails closed on an invalid release ref, disallowed Secret, checksum error, pending changeset, Job failure, or non-empty final status. Unchanged application code or image digest never permits this check to be skipped.

When an approved workload has a reviewed pending set, first create and verify a restorable database backup, record only its protected path and checksum, then run `PLAYSAY_PRODUCTION_MIGRATION_CONFIRM=APPLY:release/NN.NNN.NN:<module> scripts/ci/run-production-liquibase-job.sh update <module> <changelog-dir> <approved-db-secret> release/NN.NNN.NN <expected-pending-file>`. The expected file contains one exact `id::author::path` identity per line. The launcher must report an exact pre-update match and zero pending changes afterward; it cleans only its own Job/ConfigMap and never prints or decodes Secret values. Re-run the all-workload convergence checker before ArgoCD promotion. Schema rollback is forward-only by default; database restore is a separate destructive recovery decision made from the verified pre-change backup.

`playsay-infra` is the desired-state source, not a requirement for one managed server to control another. AX41, its guests and the Selectel RF edge do not receive SSH authority over each other. The Selectel Ansible playbook is run agentlessly over SSH from a trusted control node; currently that node is the maintainer workstation with the ignored inventory/private-key path. Jenkins, `playsay-dev` and `playsay-prod` do not hold the Selectel private key. A future dedicated operations runner is allowed only as a separately approved control plane with equivalent release-branch and credential boundaries.

The approved initial prod seed is selective: Maria Mednova, the six students attached to her at cutoff, 22 Maria-owned materials excluding the test material `hello`, 51 referenced assets/MinIO objects and 11 HTML-game enrichments. Execute imports only from a reviewed protected manifest of immutable Keycloak subjects, application UUIDs, material UUIDs and object checksums; never select by names during the write step. Do not copy other dev users or dev lesson/assignment/submission/chat history. The source remains authoritative until the final cutoff and the detailed plan's count, login, referential-integrity and object-restore gates pass.

Migration is Git-first. Do not cold-copy k3s server state, Jenkins controller state or local-path PVC directories to the AX41. Recreate dev/prod application infrastructure and the separate CI/Jenkins guest from recorded Git commits, then restore only documented application state through the committed export/import scripts. Dev receives a full encrypted PostgreSQL/Keycloak/MinIO bundle; prod receives only the filtered seed above. Raw dumps, Keycloak exports, plaintext secrets, private keys, OpenTofu state and MinIO objects stay outside Git in the encrypted off-host repository. Git contains their manifest schema, expected non-personal counts, bundle checksum and verification code.

Object Storage is not a prerequisite for the accelerated first `honey.school` cutover. Until the S3 backend is provisioned, run OpenTofu only on AX41 as `playsay`, never from Jenkins or a second session, with separate `0700` local states in `/var/lib/playsay-opentofu-state/{platform,dev,prod,ci}`. Capture an encrypted off-host copy before and after every apply. Do not copy plaintext state to the workstation or Git. After the first production stabilization window, migrate each state with `tofu init -migrate-state`, verify remote versioning/locking, then remove local plaintext state only after a tested pull/restore.

The AX41 edge is generated by the `edge-proxy` Ansible role. It owns the eight exact application/ops hosts `online`, `key`, `dev.online`, `dev.key`, `ops`, `dev.ops`, `jenkins` and `hooks` below `honey.school`, plus the exact root `honey.school` static landing; it must not claim mail. The root landing lives at `/var/www/honey-school`, contains no external scripts/fonts, links only to the product SPA at `online.honey.school` and keyboard trainer at `key.honey.school`, and uses its own `/etc/letsencrypt/live/honey.school` certificate because three production application names terminate on the separate RF ingress. During Mailjet account activation only, the role also publishes the empty validation file `/var/www/honey-school/c13ef19e66138a6862298ea788218111.txt`; remove both its Ansible task and deployed file after Mailjet marks `honey.school` Active and support confirms activation. Never expand the shared eight-SAN certificate merely to add the root. `key.*` routes to keyboard NodePort `32087`; until frontend release images use the new issuer, only the explicit `/keycloak/` path remains as a temporary compatibility proxy and must be removed after acceptance. `ops.*/keycloak/` is the canonical public OIDC route, while ops UIs on those hosts and all of `jenkins.honey.school` are limited to the WireGuard subnet. `hooks.honey.school` allows only the exact Jenkins and dev-ArgoCD POST endpoints with request/rate limits. Prod routes `/collab/ws` directly to collaboration NodePort `32086` and strips `/livekit/` before proxying signaling to prod VM port `7880`; the generic online route continues to web NodePort `32083`. Keep explicit realtime/auth/webhook locations before generic locations. Certificates and the renewal deployment hook must cover every owned hostname.

The AX41 edge is TLS 1.2-only for the root landing and all eight managed application/ops `honey.school` hostnames. On 2026-07-21, `TLSv1.3` was found enabled in the generated nginx vhosts while the same Russian-network accessibility symptom previously seen on MTS, t2 and MGTS was reported again: Keycloak did not load without VPN. The Ansible source of truth now sets `edge_tls_protocols: TLSv1.2` and enforces it both in the nginx HTTP context and in every generated TLS vhost. The HTTP-context setting is required because TLS version negotiation happens before SNI selects a named vhost. Do not re-enable TLS 1.3 before a dedicated acceptance pass from those networks. Validate every public hostname after an edge apply: `openssl s_client -tls1_2` must negotiate TLS 1.2, while `openssl s_client -tls1_3` must fail with a protocol-version alert. This policy includes the canonical public OIDC routes at `ops.honey.school/keycloak` and `dev.ops.honey.school/keycloak`.

The same RF-access incident showed a fresh Chrome/incognito client receiving HTML but leaving the large application JS/CSS transfers pending over both HTTP/2 and HTTP/1.1. Live TCP state showed repeated full-size segment loss, a collapsed congestion window and 15–30 second retransmission backoff. AX41 TCP PLPMTUD (`net.ipv4.tcp_mtu_probing=2`, `net.ipv4.tcp_base_mss=1024`) did not resolve the user's external no-VPN test, so direct Hetzner ingress is not an accepted production browser/auth path for affected Russian consumer networks.

The accepted replacement for the temporary old-VPS workaround is a dedicated Selectel Russian ingress at `94.102.89.213`, managed by `ansible/playbooks/rf-edge.yaml`. It is an Ubuntu 24.04 VM with 1 vCPU, 2 GiB RAM and a 25 GiB system disk. Host nginx, Certbot and UFW own ingress, and a bounded coturn service may additionally carry one approved `.ru` classroom canary under the shared-host contract below. The firewall permits only SSH, public HTTP/HTTPS, and that declared TURN surface. The nginx HTTP context and every generated TLS vhost remain TLS 1.2-only. Client traffic is proxied over certificate-verified TLS 1.2 to the AX41 address `65.109.55.110`.

The live stage activated on 2026-07-25 owns `honeyschool.ru`, `www.honeyschool.ru` and the public Keycloak ingress at `ops.honey.school`. The REG.RU A records for `honeyschool.ru` and `www` point to Selectel. The root now serves an independent Russian-only static landing from `/var/www/honeyschool.ru`, managed by the `rf-edge-proxy` role, with two actions for `online.honeyschool.ru` and `key.honeyschool.ru`; it no longer proxies the AX41 `honey.school` landing. Its independent Let's Encrypt certificate is stored at `/etc/letsencrypt/live/honeyschool.ru` and expires on 2026-10-23.

The Dynadot `ops.honey.school` record is an exact A record for `94.102.89.213`. Selectel exposes only the `playsay` realm and Keycloak theme resources: `/keycloak/realms/playsay`, `/keycloak/realms/playsay/` and `/keycloak/resources/`. The root, `/keycloak/admin/` and other realms, including `master`, return 404. The canonical issuer remains `https://ops.honey.school/keycloak/realms/playsay`; clients and tokens must not add or accept a second issuer. The independent certificate is stored at `/etc/letsencrypt/live/ops.honey.school`, expires on 2026-10-23 and renews through the shared HTTP ACME webroot. `certbot renew --dry-run` succeeds for both live certificates, and the deploy hook validates and reloads nginx after renewal.

The direct production origins `online.honey.school` and `key.honey.school` remain on AX41 and must not be changed when the Russian aliases are activated. On 2026-07-25 the exact REG.RU A records `online.honeyschool.ru -> 94.102.89.213` and `key.honeyschool.ru -> 94.102.89.213` became authoritative, and both Selectel proxy routes were activated over HTTPS. Each preserves the corresponding `.school` Host/SNI upstream, verifies AX41 TLS and rewrites absolute application/websocket URLs back to the `.ru` alias only in static HTML, JavaScript and CSS payloads. It must never rewrite `application/json`: API responses can intentionally contain both supported origins, including the `.ru` and `.school` lesson-link copy choices. Public full-transfer smoke returned the complete web JS (`1,157,070` bytes), web CSS (`226,388` bytes), keyboard JS (`356,669` bytes) and keyboard CSS (`64,663` bytes). HTTP redirects to HTTPS, TLS 1.2 succeeds and TLS 1.3 is rejected for both aliases.

The independent certificates are stored at `/etc/letsencrypt/live/online.honeyschool.ru` and `/etc/letsencrypt/live/key.honeyschool.ru`; both expire on 2026-10-23. Targeted renewal dry-runs succeed, the Certbot timer and nginx deployment hook are active, and a second Ansible apply returns `changed=0`. The frontends derive login and logout callbacks from `window.location.origin`, and `scripts/configure-keycloak-prod-rf-aliases.sh` idempotently adds both aliases to the existing production client without changing its issuer. PKCE authorization smoke for both `.ru` callbacks returns the Keycloak login page. `dev.*`, `jenkins.honey.school` and `hooks.honey.school` remain directly on AX41.

Final acceptance still requires complete login and application loading from a Russian Chrome/incognito connection without VPN. During initial DNS propagation, Dynadot anycast nodes intermittently alternated the previous `ops.honey.school -> honey.school` CNAME and the new exact A record `ops.honey.school -> 94.102.89.213`, even under the same SOA serial. Before declaring the RF login path accepted, repeat authoritative and public resolver queries until they consistently return the Selectel A record; do not introduce a second issuer as a workaround.

Reconcile only the Russian ingress role without touching Docker, k3s, Amnezia or the existing `play-and-say.ru` vhost. Run it from a clean worktree of the exact pushed numeric release branch. The wrapper rejects `develop`, topic branches, detached/unpushed revisions and production apply without an explicit matching approval variable:

```bash
cd /path/to/playsay-infra-release-worktree

PLAYSAY_RF_EDGE_INVENTORY=/absolute/path/to/ignored/rf-edge/hosts.yaml \
  scripts/apply-rf-edge-release.sh --check

PLAYSAY_RF_EDGE_APPROVED_RELEASE=release/1.001.05 \
PLAYSAY_RF_EDGE_INVENTORY=/absolute/path/to/ignored/rf-edge/hosts.yaml \
  scripts/apply-rf-edge-release.sh --apply
```

The default operation is not implicit: the operator must choose `--check` or `--apply`. Always review the complete check-mode diff first. The release branch must contain the Selectel role, landing and routes even though their execution happens from the control node; this keeps the live edge reproducible without creating an AX41-to-Selectel management dependency.

### Selectel classroom collaboration route

The independent classroom collaboration/Yjs route is specified in [`rf-edge-collaboration-route.md`](rf-edge-collaboration-route.md). Production desired state is `collaboration.regionalRouting.mode=rf-two-hop`; dev remains `off`, and production `off` is rollback only. Do not infer collaboration behavior from the LiveKit signaling or media flags. Before application delivery, require zero active lessons, run the reviewed RF playbook in check mode, apply the exact `/collab/ws` edge support, and require a second check with `changed=0`. Run `scripts/validate-rf-classroom-collaboration-route.sh --static`, `scripts/validate-rf-collaboration-config.sh`, `scripts/collect-classroom-collaboration-propagation.sh --self-test`, and `scripts/collect-production-media-window.sh --self-test`; then verify nginx/collaboration health, unchanged listeners/UFW, and the direct/RF unauthenticated authorization boundary without a token-bearing query.

After the application release is delivered, prove fresh `.ru` tokens select regional `/collab/ws` and `.school` remains direct, then immediately use two no-VPN browsers, close unrelated tabs, measure sanitized drawing propagation, and collect authenticated production metrics for the identical UTC window. Accept only one two-participant lesson when p95 is below 300 ms, every update is below one second, and reconnect/stale/backpressure/snapshot/restart gates are all zero. On any breach, set only collaboration mode to `off` for fresh tokens and let old RF sockets drain; do not restart nginx/collaboration, touch LiveKit/coturn, or modify identity/persistence. Never copy raw collaboration access lines: both exact `/collab/ws` ingress locations have access logging disabled because their query contains a token.

### Selectel classroom media relay

#### Regional routing release parity and media path

The `.08` restoration delivery and its still-open authenticated/no-VPN acceptance are recorded in [`20260904-release-01.006.08-regional-media.md`](../migrations/ax41/evidence/20260904-release-01.006.08-regional-media.md). Consult that evidence before treating deployment health as media-path acceptance.

The RF metric-presence check must consume the full exporter response; its self-test includes a large response and an absent metric. Treat any collector parse/tunnel/write error as an invalid preflight and repeat after correction, even if CSV rows were printed.

The 2026-09-09 lesson exposed a false-zero RF allocation metric: LiveKit recorded two Selectel TURN connections and the RF host had six UDP sockets in the configured relay range, while the collector exported zero because it parsed the `ss -H -lun` peer-address column. The corrected collector uses the native bounded source-port filter, captures a successful socket query before opening the temporary textfile, and preserves both metric names with an identical integer value. Never accept exported zero while stable LiveKit evidence says `connectionType=turn` through the RF edge.

After any collector delivery, run `/usr/local/sbin/playsay-validate-rf-edge-media-relay --monitoring`; the wider shared-host preflight remains `/usr/local/sbin/playsay-validate-rf-edge-media-relay --configuration`. Monitoring mode refreshes the textfile and compares both allocation metrics with an independent bounded kernel query without printing addresses. During a stable `.ru` TURN session require equal positive values; after every allocation drains require equal zero values. A missing, duplicated, malformed, negative, unequal, or persistently stale sample invalidates preflight. The diagnostic kernel query is `ss -H -lun 'sport >= :49152 and sport <= :49251'`; retain only the aggregate line count in evidence.

For a collector/validator-only hotfix, invoke `scripts/apply-rf-edge-release.sh --check --monitoring-only` and then the identically scoped `--apply --monitoring-only`. The tag installs exactly those two files and has no service notification. Reject a full-play preview that contains unrelated drift or a service handler; do not use a broad reconciliation as a shortcut for this monitoring repair.

The production collector propagates aggregate parsing failures to its exit status. The lazily created snapshot `retry` histogram label can be absent before the first retry: its count is zero only when another snapshot histogram series is independently present. Absence of the entire snapshot histogram remains a failure; do not use an unconditional zero fallback or equate unavailable metrics with healthy operation.

The authorized TURN verifier accepts UTC `Instant` expiry timestamps with or without fractional seconds and still rejects expired credentials. Run its `--self-test` before obtaining the fresh operator token; do not report a timestamp parser failure as a TURN allocation failure.

The intended authorized production `.ru` media path is browser ↔ Selectel coturn ↔ AX41 LiveKit, for camera, microphone and screen share in both directions. `/livekit` nginx is signaling only. Production media restoration targets `signalingMode=rf-two-hop` and `mediaMode=rf-turn-relay`; `off` remains the independent rollback state, not evidence of a successful repair. Preserve collaboration settings and the direct `.school`/dev baseline.

Before delivery, use matching candidate platform/infra checkouts and run locally:

```bash
node scripts/verify-regional-routing-binding.mjs /absolute/path/to/candidate-platform
node --test scripts/validate-regional-routing-release.test.mjs
sh scripts/validate-regional-routing-release.sh /absolute/path/to/candidate-platform WORKTREE CURRENT_PROD_INFRA_REF
```

The first command renders prod/dev/media-only rollback Helm settings and exercises those non-secret settings through the candidate's real application YAML and selector. It uses synthetic credentials and no remote requests. `WORKTREE` is only for local preparation; release validation must use immutable source refs. Before finalization, reconcile the routing implementation and guard into develop in both repositories. The platform finalizer runs the infra preservation guard against both candidate source and the actual API image's `build.commit`, and refuses missing bindings/tests or an unexplained production routing downgrade. Static guard success is not behavioral or live-media evidence: API CI tests and the local rendered-config test remain mandatory. A reviewed candidate manifest may declare `regionalRoutingReview: media-only-rollback` to allow only the media downgrade while retaining signaling; record the reason in release evidence. Do not bypass the guard or reuse an untested image.

After owner authorization and a fresh zero-participant check, inspect the actual edge configuration and run bounded TURN UDP/TCP/TLS allocation/data diagnostics. Inspect Selectel-to-AX41 connectivity and the declared AX41 media firewall/DNAT path. Self-relay TURN tests and a successful TCP connection to LiveKit are prerequisites, not proof that a browser's camera reaches LiveKit through Selectel. The fresh API-credential allocation and two-browser no-VPN acceptance below remain required. If this audit reveals missing edge rules, prepare a reviewed Ansible correction; do not improvise a live nginx/firewall change.

Checks/development authorization is distinct from commit/push/CI/deploy authorization. Report the local result and obtain the owner's explicit delivery instruction; recheck zero active lessons immediately before any rollout. No service restart, DNS/secret rotation, capacity expansion or paid VM is implied.

For continuous signaling-route evidence, deliver an independent random Basic-auth credential through the protected operator channel before applying either host. Store its AX41 verifier at `/etc/playsay/rf-edge-observability.htpasswd` as `root:www-data` mode `0640`; store the matching curl configuration at `/etc/playsay/rf-edge-observability-curl.conf` on RF as `root:root` mode `0600`. Never reuse or print the TURN secret. The RF timer probes every five seconds, keeps at most 24 hours of timestamped samples under `/var/lib/playsay/rf-edge-observability`, and sends only to the exact authenticated VictoriaMetrics import location. Require fresh RF→AX41 phase metrics, independent AX41→RF and AX41-nginx→LiveKit probes, both nginx outcome counters, and a fresh RF timestamp before relying on route alerts.

After a route alert, wait through the five-minute post-alert interval, then run on the production guest:

```bash
scripts/collect-classroom-route-incident.sh \
  --base-url http://127.0.0.1:32085/victoria-metrics \
  --alert-epoch <epoch> \
  --output /protected/evidence/classroom-route-incident-<epoch>
```

The bundle contains only aggregate probe phases, nginx outcomes, allowlisted LiveKit disconnect reasons, TURN outcomes, NIC/conntrack/UDP/resource values, and clock status/offset. Keep it at most seven days. An RF→AX41-only failure with healthy reverse/local probes localizes the boundary but does not prove a named carrier or provider block.

The Russian classroom TURN contour runs on the existing Selectel RF edge; no paid VM, resize, disk, address, or provider resource is added. The bounded contract is [`rf-edge-media-relay.md`](rf-edge-media-relay.md). LiveKit remains on AX41. coturn has configuration, secret, `turn.honeyschool.ru` certificate/key, listeners, quotas, service limits, and metrics independent from nginx, but both services deliberately share the 1-vCPU/2-GiB host and kernel.

Use only the established ignored `ansible/inventories/rf-edge/hosts.yaml`, `ansible/playbooks/rf-edge.yaml`, and numeric-release wrapper shown above. The playbook accepts only the established inventory identity `playsay-selectel-rf-edge`, then applies `rf-edge-proxy` followed by `rf-edge-media-relay`. Before check/apply, point `turn.honeyschool.ru` at the established edge, issue its independent certificate, and deliver the same independently generated 64-character lowercase hex secret to `/etc/playsay/rf-edge-media-relay-auth-secret` and the protected production api-gateway Secret without printing it. The role keeps the ACME archive root-only and installs `root:turnserver 0640` runtime certificate/key copies below `/etc/coturn/certificates`; renewal refreshes those copies and queues a production TURN certificate reload for the next idle check. See [Selectel production TURN certificate activation](#selectel-production-turn-certificate-activation). Review check mode during a zero-active-lesson window because a pending coturn change may require restart; nginx must never be restarted as part of relay rollback.

Run repository syntax from any branch, then check and apply only from the clean pushed numeric release as described above. Immediately rerun check after apply and require `changed=0`; any second-pass change blocks canary enablement. The live allocation validator reads the REST secret inside its root-only process, passes only five-minute derived credentials to `turnutils_uclient`, suppresses raw probe output, and prints sanitized PASS labels:

```bash
scripts/apply-rf-edge-release.sh --syntax

ssh -i /absolute/path/to/key root@RF_EDGE \
  /usr/local/sbin/playsay-validate-rf-edge-media-relay --configuration

# Zero-active-lesson window only; routing remains off.
ssh -i /absolute/path/to/key root@RF_EDGE \
  /usr/local/sbin/playsay-validate-rf-edge-media-relay --allocations
```

Preflight requires DNS and certificate name/chain/expiry, `nginx -t`, active nginx/coturn, default-deny UFW, the exact listener set, loopback-only exporter, Selectel-to-AX41 reachability, invalid-credential rejection, real REST-secret allocations and bidirectional data over UDP/TCP/TLS, shared-host headroom, and a rehearsed flag-first rollback. An open socket is not allocation evidence. Then run two `.ru` browsers in relay-only mode with camera, microphone, bidirectional subscriptions, and one screen-share start/receive/stop cycle; prove the selected relay address is the RF edge without retaining candidates or addresses in evidence.

The first 2026-09-01 no-VPN canary failed as `SIGNALING_ROUTE_UNAVAILABLE`: LiveKit observed relay-class candidates while room tokens still named direct `.school` signaling; LiveKit recorded signal-source closures and replacement loops, Selectel remained healthy, and VPN restored both clients. Evidence is in `migrations/ax41/evidence/20260901-rf-classroom-signaling-canary-failure.md`. A later canary proved RF/AX41 two-hop signaling was reachable but failed as `REGIONAL_MEDIA_NOT_SELECTED_OR_AUTHENTICATED`: active participants had zero observed RF TURN allocations, TURN authentication failures, repeated resumes/source closes, RTT p95 about `2.3 s`, jitter p95 about `87 ms`, and loss p95 about `4.6%`, while the shared RF host remained healthy. A protected comparison returned only `match` for the production API and coturn secrets, so rotation was not required. Evidence is in `migrations/ax41/evidence/20260901-rf-classroom-media-canary-failure.md`.

Application support is deployed first with `livekit.regionalRelay.signalingMode=rf-two-hop` only after its independent signaling gate passes and with `livekit.regionalRelay.mediaMode=off`. The temporary legacy value `livekit.regionalRelay.mode=rf-origin-relay` maps to the same signaling-on/media-off state and must not enable media. Before any edge apply, run `scripts/validate-rf-classroom-signaling-route.sh --static`; after the reviewed RF release, run its `--probe` mode and require bounded unauthenticated responses from both `.ru` two-hop and `.school` direct paths. Then run RF Ansible check/apply during a zero-active-lesson window and repeat check with `changed=0`; nginx and coturn must remain healthy. The explicit RF `/livekit` locations preserve the path and WebSocket Upgrade over verified TLS 1.2 to `online.honey.school`, disable buffering and never perform response substitution. RF and AX41 dedicated signaling logs contain only epoch time, response/upstream status and duration; they exclude request URI/query, addresses, headers, cookies, credentials and identifiers.

Before canary enablement, run `scripts/collect-rf-media-relay-window.sh --self-test` with the workstation's `/usr/bin/awk`, then require a non-empty timed RF CSV and summary plus authenticated `scripts/collect-production-media-window.sh` aggregates for the identical UTC interval. Copy only the two dedicated privacy-safe signaling logs to protected temporary files and aggregate the exact epoch interval with `scripts/collect-classroom-signaling-nginx-window.sh --rf-log RF_LOG --ax41-log AX41_LOG --start START_EPOCH --end END_EPOCH`; delete the temporary copies after recording aggregates. Pipe only already time-bounded LiveKit logs into `scripts/collect-livekit-signaling-window.sh --signaling-contour rf-two-hop`; that collector emits event counts and never raw lines. Missing sources, empty input, parse/tunnel/exporter errors, or unavailable authenticated metrics block enablement. Classify RF/AX41 signaling, LiveKit continuity, TURN/media, shared-host pressure, Selectel-to-AX41 reachability, application/collaboration WebSockets, and client resources separately; store no URI/query, address, cookie/authorization, credential/token, SDP/candidate, or participant/room/lesson identifier.

In a proven zero-participant preflight window, the two signaling-route counters, two media-policy counters, and RTT/jitter/loss histograms may legitimately have no event series yet. The production collector emits bounded zeroes for only those seven aggregates when the independently scraped `livekit_participant_total` is present and exactly zero. It must still fail closed if that participant source is absent, if participants are nonzero while an aggregate is missing, or if the core target gate is not `1`; never replace the query with an unconditional `or vector(0)` fallback.

Only after those gates may a separately reviewed production config release change `livekit.regionalRelay.mediaMode` to `rf-turn-relay`; `signalingMode` remains `rf-two-hop`. First compare the API Secret and RF auth file only in process memory and emit only `match|mismatch`. Then a protected verifier must obtain a fresh authorized exact Origin `https://online.honeyschool.ru` room token, validate the response shape without printing the token or credential, and use that exact credential for a real RF allocation and bidirectional-data check. Direct `.school` must still return `wss://online.honey.school/livekit` without regional media. Repeat a two-browser `.ru` smoke without VPN with camera, microphone, bidirectional subscriptions, and one screen-share cycle. On each classroom shell require `data-media-all-relayed="true"`, a positive `data-media-peer-connections`, and `data-media-transport-class=turn-udp|turn-tcp|turn-tls`; these values are derived in memory from the selected candidate pair and never retain addresses, URLs, candidate ids, SDP, room, or participant data. Correlate them with nonzero coturn `active_turn_allocations`. Signaling logs, RF bandwidth, a policy response alone, or a generic relay candidate are not media proof. Any `server lost`, persistent `checking`, signal-source close, unexpected duplicate identity, signaling/media reconnect, missing RF allocation, or threshold breach triggers the reviewed media-only `off` release; allow allocations to drain and verify `.school`, RF web/API/signaling, nginx, LiveKit, identity, attendance, and classroom data.

Monitor the complete 45-minute lesson and stabilization interval through an SSH tunnel to loopback node-exporter plus authenticated production VictoriaMetrics. Pass requires zero media reconnects, packet loss below `2%`, RTT p95 below `300 ms`, jitter p95 below `50 ms`, total edge CPU below `70%`, at least `512 MiB` available memory, RX and TX each below `30 Mbps`, healthy nginx/coturn, and zero swap, OOM, UDP-buffer errors, nginx/coturn restarts, or allocation failures. Correlate participant continuity, NACK, pod restarts, RF/API/WebSocket health, and relay values for the exact window. Report chat-WebSocket reconnects separately: a media pass does not close that defect. Evidence contains only aggregate timestamps and values.

Run `scripts/collect-production-media-window.sh` on the production guest against `http://127.0.0.1:32085/victoria-metrics`, passing the exact UTC start/end as epoch seconds. It returns only aggregate CSV values for joins/continuity, RTT, jitter, loss, NACK, restarts, UDP errors, core targets, RF blackbox probes, and collaboration health. The current production metrics do not expose chat-WebSocket reconnect count, so the collector emits `not_available`; record the browser observation separately and do not infer zero. Correlate that CSV with the RF-edge collector by the same timestamps, never by participant or room labels.

Rollback sets only `livekit.regionalRelay.mediaMode=off` through the reviewed production GitOps path, affecting new room-token media responses while preserving healthy `signalingMode=rf-two-hop`. Do not terminate active allocations, restart nginx or LiveKit, mutate lesson/collaboration data, alter DNS, or touch a legacy host. After allocations reach zero, coturn alone may be stopped; verify nginx and the `.ru` web/API/WebSocket signaling paths remain healthy. The certificate activation timer consumes the production pending marker after verified idle activation and TLS fingerprint confirmation. Sustained media routing requires authenticated continuous monitoring. A dedicated/second relay, resize, wider range, or more concurrency requires a separate reviewed provider-state/capacity change.

#### Lesson admission and expired media-credential recovery

Diagnose shared-link admission before room-token or media. For a bounded UTC/MSK window, compare only aggregate `LINK_STARTED`, `REMEMBERED_SESSION_REJECTED`, email challenge, Lobby, assertion and `CONFIRMATION_ABANDONED` outcomes. An accepted link with no later proof stage is an unfinished identity-confirmation handoff; it is not a room-token, LiveKit or TURN failure. Retain counts and coarse lesson state only. Do not copy subjects, emails, link aliases/capabilities, attempt secrets, authorization URLs, room tokens, addresses, raw authentication errors or lesson content into logs, evidence or chat.

For an established classroom that loses media, align the same bounded interval across browser lifecycle, privacy-safe signaling counts, LiveKit resume/connection aggregates and coturn authentication aggregates. Signaling reachability does not prove RTC recovery. If a page reload obtains a fresh authorized room token and restores bidirectional media while the mounted session repeatedly retries with expired regional credentials, use reload as the immediate participant workaround. Do not restart coturn, LiveKit, nginx or k3s, rotate secrets, change DNS/firewall, or interrupt other active lessons for this application-session defect.

Deliver the permanent application correction non-disruptively through the normal numeric-release GitOps path, rebuilding only affected web and API Gateway images. Before promotion require a zero-active-lesson check and reviewed immutable digests. Do not include coturn/LiveKit/edge configuration changes unless separate evidence identifies an independent infrastructure defect. After sync, record ArgoCD readiness separately from user acceptance.

Accept lesson entry first in fresh desktop and phone browser contexts: the shared link must be visibly accepted, verified-email and teacher-Lobby confirmation must settle, and classroom pre-join may appear only after identity proof and assertion handoff. Then accept media recovery in a separate two-participant `.ru` lesson: keep the established connection beyond credential expiry, interrupt only learner media, require one fresh-token recovery, one current participant per identity, renewed TURN allocation and restored inbound/outbound media. Store only expiry class, bounded outcome/timing and coarse `TURN_UDP|TURN_TCP|TURN_TLS` transport.

If either path regresses, return only web and API Gateway to their previous reviewed immutable digests through GitOps and repeat the corresponding acceptance. During rollback the participant reload workaround remains valid. Preserve lesson/admission/collaboration data and the healthy signaling route; do not substitute a coturn/LiveKit restart or secret/network change for application rollback.

Do not copy the AX41 private certificate key to Selectel. `ops.honey.school` already uses its independent Selectel ACME certificate and unattended HTTP renewal. The Russian aliases use their own Selectel certificates and do not replace or join the AX41 `.school` certificate. Keep the canonical production issuer `https://ops.honey.school/keycloak/realms/playsay`; adding an application alias must not change the issuer string.

Production frontend release `release/1.001.04` permanently removes the render-blocking Google Fonts request: web bundles Manrope, while keyboard bundles Manrope and Roboto Flex. The promoted immutable digests are web `sha256:8a8eaf71c7fbca52553e39ce32572532213201b94fe6462afcf991af0ba9f71b` and keyboard `sha256:598b52ba9327142903dcfd44c49c801c2f076895f4d607805cc9c50f7d0734ca`. A cache-disabled Chrome reload observed only local `.woff2` resources over TLS 1.2 and no request to `fonts.googleapis.com` or `fonts.gstatic.com`; the temporary AX41 HTML substitutions were therefore removed. Keep the local-font test coverage and do not reintroduce render-blocking third-party font delivery.

Production release `release/1.001.06` promotes platform commit `991dae044e5354f4a08144c756353e1ae2ce79e2` after the complete 11-module Jenkins dispatcher succeeded and the RF issuer hotfix rebuilt only the two affected frontends. It contains the JPG annotation-scroll fix, live exercise-answer synchronization, the homework detail/opening fix and explicit canonical issuer selection for both `.school` and `.ru` browser origins. The main runtime digests are API `sha256:923b8b771173d9b2649017b74d402e8e7b52315cdc6b52254e751439dc653c5f`, web `sha256:a05f074164da9af083621cfdb6aa6092f6d86756bcade2ecd89e138096633380`, keyboard `sha256:0b388568bbd581b5f638ecf2927fdc8f0380886b11059b67f8e0b868d52bf0b6`, collaboration `sha256:0b7fa7d6a60f02eec3484aef7fc7c081b54e6233c33c4cc8744650787b9a53bc` and vocabulary `sha256:a0078708600da555dc52768ea8b896822c6861af46e72eb2f41db9ec09b70db1`; every promoted workload renders `repository@sha256`. A pre-release logical backup under `/var/backups/playsay/release-1.001.06-20260726T090005Z` passed archive-list and checksum validation. All 15 ArgoCD applications reached `Synced/Healthy`. Direct `online.honey.school` and the Selectel alias `online.honeyschool.ru` returned the identical complete JS bundle and API `UP`; browser smoke on `online` and `key` for both direct/RF domains observed only the canonical `https://ops.honey.school` authorization endpoint, no legacy issuer, no `redirect_uri` error and no page errors. The Selectel edge also rewrites the legacy issuer string as rollback protection for an older cached frontend without changing the canonical issuer. RF TLS 1.2 succeeds and TLS 1.3 is rejected with protocol-version alert. Roll back by returning the production root to `release/1.001.04`; do not rebuild images.

Production release `release/1.001.07` promotes platform branch HEAD `1c068b10c8c435a8ae20f9f9621d70a865f9cc9c`; its product images were built from the last behavior-changing commit `a171a7eda31f9faf8252cc5081a8435f3a12012e`, while the later commits only harden CI routing and release finalization. The original complete 11-module dispatcher succeeded and produced immutable production digests. Release dispatchers 3 and 4 subsequently lost their dynamic Kubernetes agents (`ClosedChannelException`/agent removal) before completing the candidate gate, so the operator ran the same committed `validate-ci-contracts.sh`, `prepare-release-candidate.sh` and `finalize-release-candidate.sh` scripts locally against the unchanged protected branch SHA; all 29 CI contract tests and all Helm render/digest invariants passed, and infra candidate `84ac3295ab47cec4f3aaf429bbd25e0c843caf18` reached `status: ready`. The promoted runtime digests are API `sha256:6feb06d55d3dca9b5324475c9eb0ad25a01c4c9a6767a3f7260d6821858af76e`, web `sha256:b5ed74c790d33bb501185275672e027667c3fde4a0eda89e90092c25c75f49f7`, keyboard frontend `sha256:7eedcb455b1fcbd5eafc0c19ada34141d7819dccb0eb5e939a4c840626fb5c18`, keyboard backend `sha256:251600a2e9b2607daf18385e8ede7f97b73ba89eca18e5252d587b8e8ff803b5`, collaboration `sha256:cb3848db09141107446eb563f1244f1e8c68d63046203526e25679d47389c2f0`, media `sha256:26bdc82b5bbc3a6813595938ad29e470a24098ce5325f854ba85d57e504147ec`, registration `sha256:b72b368101e2b5967dae8c656489e29082c1f579f3bf3c0688a34d63254f834a`, vocabulary `sha256:28eb75fca7630e653e8844b52cb700cc61d9305c833a8b5f74b03ea2c6b1fd6a` and AI tutor `sha256:0b0137ba630ca92789f036ee0b8631ac444e641ee8b53269885c7d5ce8226e6d`. There were no Liquibase or SQL changes. Pre-release logical backup `/var/backups/playsay/release-1.001.07-20260726T203004Z` passed archive-list and checksum validation. All 15 ArgoCD applications reached `Synced/Healthy` at the candidate revision, all running workload images exactly matched the candidate digests, and no pod remained unready. Direct and RF application/API endpoints returned HTTP 200 and API `UP`; the RF bundle differed from the direct bundle only by the approved legacy-issuer rewrite. Headless Chromium loaded `online` and `key` on both `.school` and `.ru` without page errors and every sign-in flow reached only `https://ops.honey.school/keycloak/realms/playsay` with the origin-specific callback. Roll back by returning the production root to `release/1.001.06`; do not rebuild images.

Production release `release/1.001.08` promotes platform commit `27776832d320eaf38546347ab913b90f1020935a` for the 100-lesson desired-state profile. Jenkins release dispatcher 5 successfully built web `sha256:b942772e6051753db7ba1a30bbcc5f96af2908b4dc4ffd3a8b1475f6cde884aa` and collaboration `sha256:be50ff7dd5927ae775a57f8d141ea758ecf10532279319dd806d29dc02d8282d`, then lost its finalizer agent; the committed 29-test CI contract and fail-closed finalizer were run locally and candidate `ecdec5cfa58d8740253fb2ae3cab8bcef57b3b00` reached `ready` after removing generated null metadata that had masked chart defaults. There were no Liquibase or SQL changes. Backup `/var/backups/playsay/release-1.001.08-20260727T144520Z` passed checksums and `pg_restore -l` for application, keyboard and Keycloak databases. AX41 and prod guest use the widened UDP/TURN ranges and sysctl profile; idempotent DNAT leaves exactly one rule per required port. All 16 ArgoCD applications, including new production monitoring, reached `Synced/Healthy`; no pod remained unready, runtime web/collaboration digests matched the candidate and every VictoriaMetrics application/LiveKit/node/cAdvisor/blackbox target reported `up=1`. Direct and Selectel RF web/API endpoints returned HTTP 200/`UP`; TLS 1.2 succeeded and TLS 1.3 was rejected on the RF alias. Headless Chromium loaded all four online/key direct/RF origins without page or request errors, and every sign-in flow reached the canonical `ops.honey.school` issuer with the correct origin-specific callback. This deployment does not certify 100 simultaneous lessons: the external two-generator browser capacity gate in `docs/capacity-100-lessons.md` remains required. Roll back application GitOps to `release/1.001.07`; keep widened network ranges until metrics show zero active ICE/TURN allocations.

Production release `release/01.004.01` enables `email-service` with the primary Mailjet API key and the verified `honey.school` sender domain. The first candidate `release/01.004.00` exposed a fail-closed Helm defect: Mailjet pods still referenced mandatory SMTP keys. Fix release `01.004.01` scopes secret references to the selected provider and keeps its credentials mandatory. Jenkins release dispatchers 11 and 12 marked both candidates ready without rebuilding unchanged platform images; the accepted platform commit is `fdc133188e98f6549d71a3a1d5b9bc711eee2cbb`. Backup `/var/backups/playsay/release-01.004.00-20260817T201447Z` passed checksums and archive-list validation for application, keyboard and Keycloak databases. All 18 ArgoCD applications reached `Synced/Healthy` at infra commit `6086d0d43a3c8b8648dc04aef3bd97762be67214`; the email pod is ready with zero restarts. All seven Mailjet Event API callbacks are `alive`, version 2, and the authenticated public webhook smoke returned HTTP 200. Roll back GitOps to `release/01.003.00`; no database restore is required because the release contains no schema change.

Production hotfix `release/01.004.13` enables reusable lesson links with roster-aware email confirmation, teacher-controlled Lobby admission, kick/readmit, one-time Keycloak assertions and optional 30-day remembered entry without mutating user passwords. Jenkins dispatcher 38 accepted platform commit `9812e78400c2b8747537f7fe97e43bfffaaaef29`, built the numeric branch at `b15c57a619dddd0e7172b7c9b7aea682f7d0e6f0`, and marked candidate `d7678a7ce818f75dc35fba54f58ee966d8c5ff25` ready. The operator applied the four additive/cascade Liquibase changesets before rollout, deployed with issuance disabled, configured the conditional Keycloak flow, and enabled issuance only in infra commit `fdd82a93c8cc236374a16b29fbb076a386a66693`. Backup `/var/backups/playsay/release-01.004.13-20260826T175446Z` passed SHA-256 and archive-list validation with 377 application, 84 keyboard and 536 Keycloak entries. All 19 ArgoCD applications reached `Synced/Healthy`; direct and RF origins returned HTTP 200/API `UP`, the assertion was one-time, the remembered cookie was persistent for 30 days, and password credential metadata remained unchanged. Evidence: `migrations/ax41/evidence/20260826-release-01.004.13.md`. Rollback first disables lesson issuance, restores the ordinary browser flow binding, and then returns the production root to `release/01.004.12`; use the verified archives only if a separate incompatible schema or Keycloak recovery decision requires restoration.

Production release `release/01.005.00` reconciles all installed numeric release history into `develop` and enables worksheet import through staged GitOps commits. Jenkins dispatcher 39 accepted platform branch head `b15c57a619dddd0e7172b7c9b7aea682f7d0e6f0`; production uses the immutable worksheet image `sha256:c5e2b5df6d12e7d9c0f8443aa55af4663a3309d10e31ff53d834fbecd7ed2966`. The rollout created the retained `worksheet_import` database and restricted staging bucket, ran one bounded Liquibase changeset, enabled the internal service with the stub provider, passed local synthetic JPEG/PDF review/materialization, and only then enabled the public gateway. Pre-change and post-enablement logical backups passed checksum and archive-list validation, all 19 ArgoCD applications remained `Synced/Healthy`, and direct/RF API, OIDC, browser, keyboard and realtime checks passed. Evidence: `migrations/ax41/evidence/20260828-release-01.005.00.md`. Rollback disables the worksheet gateway first, then its service, and returns the production root to `release/01.004.13`; retain the new database and staging data unless a separately approved restore is required.

Production hotfix `release/01.005.03` restores compact reusable lesson links on both `online.honeyschool.ru` and `online.honey.school` and preserves the originating application domain through login and password recovery. Platform `develop` and the numeric release both use source commit `2a3987a6556fb56cbc13fbaa7a691c8fdbc0329b`; immutable API and web digests are recorded in the ready candidate. A fresh four-database logical backup passed SHA-256 and archive-list validation, and the bounded production Liquibase Job applied exactly the reviewed additive compact-link changeset before rollout with zero pending changesets afterward. All 19 ArgoCD applications reached `Synced/Healthy` at infra candidate `0da1a441d63af3c4b2913d253c2bb8ee1c4f2e59`. Browser acceptance on both origins confirmed public compact resolution, fragment removal, origin-specific OIDC callbacks and keyboard-accessible forgot-password continuity. Follow-up RF-edge release `release/01.005.04` excludes API JSON from Selectel origin substitution, so `.ru` responses retain the explicit `.school` copy choice; its check/apply passed nginx validation and the repeated disposable production lesson journey passed compact/legacy entry, both origins, Lobby, remembered entry, kick/readmit, rotation/revocation and cleanup. Bounded reset canaries for the assigned teacher and reported student each reached `SENT / MAILJET_API / DELIVERED / sent`; inbox placement and completion remain owner-confirmed. The disclosed incident link was rotated from inactive revision 1 to active revision 2 through the authorized application endpoint without replaying or retaining the old token. Evidence: `migrations/ax41/evidence/20260830-release-01.005.03.md`. Roll back the production root to `release/01.005.02` for the application hotfix and reapply RF-edge release `release/01.005.03` for the edge-only change; retain the additive nullable columns.

For an edge-only reconciliation that does not run the host, virtualization, firewall, WireGuard or Cockpit roles:

```bash
cd playsay-infra/ansible
ansible-playbook \
  -i inventories/hetzner-ax41/hosts.yaml \
  playbooks/ax41-host.yaml \
  --tags edge-proxy
```

For a reviewed route/log-only reconciliation that must preserve an unrelated pending landing-page or asset update, use the narrower `--tags edge-proxy-routes` from the exact numeric release. Run `--check --diff` first and require that only the declared nginx route/TLS file changes; then apply and repeat check with `changed=0`. This tag still validates nginx before and after the reload and never bypasses the Ansible source of truth.

For the classroom route probes and privacy-safe correlation rollout, use `--tags classroom-route-observability` on the AX41 host playbook and `scripts/apply-rf-edge-release.sh --check|--apply --route-observability-only` on Selectel. This scope excludes landing pages, firewall, coturn and the node-exporter service configuration; it may render the two managed nginx route files, activate the RF probe timer and gracefully reload nginx after validation. Require a zero-participant window, review both diffs, record service restart counters before and after, and require a second check with `changed=0`.

For the HTML-game upload emergency, use `--tags html-game-upload-routes` on the AX41 host playbook and `scripts/apply-rf-edge-release.sh --check|--apply --html-game-upload-only` for Selectel. These source-controlled modes change only the production `online` route file, validate nginx, and activate it through a graceful reload; they do not render landing pages, touch firewall/packages, or run coturn. When a production TLS site already has the two legacy material/lesson upload paths, the scoped change extends that location to catalog creation and revision upload. Review the check-mode diff for the one changed location header and unchanged proxy settings. On a site without those paths, review the new scoped four-path `21m` block. Run a second check for idempotence and verify all four paths on both production TLS sites and the web container before enabling game writes. A later full route reconciliation replaces the managed emergency block with the equivalent location already present in the complete templates.

The active AX41 split is prod 8 vCPU/38 GiB, dev 2 vCPU/10 GiB and CI 4 vCPU/8 GiB, leaving approximately 6 GiB of the host's 62 GiB usable RAM for Ubuntu, KVM/libvirt, edge routing, VPN and filesystem cache. The 14 guest vCPUs share 12 host logical CPUs without pinning (`1.17×` overcommit); each CI build remains capped at one CPU except the API gateway Gradle container, which may use two, and Jenkins admits at most four agents. Raising CI vCPUs is planned only with lower CI CPU weights than prod and after a host/prod CPU measurement (`speed-up-api-gateway-ci-build`, section 4). On 2026-07-20 08:50-09:40 Europe/Moscow the old combined VPS used `0.87` compute cores on average (p95 `0.95`, max `0.98`) while `43.9%` average iowait, `0.53 GiB` available memory and active swap made headline CPU/load look much worse. Kubernetes working set was at most `5.95 GiB` in that lesson window and `6.24 GiB` across 2026-07-13 through 2026-07-20, including Jenkins. With Jenkins moved out, 10 GiB is the initial dev allocation. Change guest CPU/RAM only through reviewed OpenTofu. During a four-agent CI trial, reduce `MAX_PARALLEL_MODULE_JOBS` to `1` or `2` if CI reports an OOM kill, sustained swap growth, `MemAvailable` below 1 GiB, or if prod readiness/latency degrades. Do not enable memory ballooning; alert if host `MemAvailable` remains below 4 GiB for 15 minutes and do not increase a guest until sustained swap or memory pressure is ruled out.

OpenTofu remains the source of truth even though day-to-day operations are visual. Cockpit with the Machines/libvirt view is available only through the management VPN for host/VM status, graphs, storage, console and routine start/stop/reboot; Headlamp shows Kubernetes, and ArgoCD/Jenkins show delivery state. Do not create/delete VMs or change CPU, RAM, disks, networks or autostart in Cockpit: submit the change to Git, inspect the OpenTofu plan and apply it after review. Production apply is always a separate manual approval. If an emergency requires a direct Cockpit/`virsh` change, reconcile it into Git immediately and require a clean drift plan afterward.

## Vocabulary service

`vocabulary-service` разворачивается ArgoCD в `playsay-dev`, использует общий `playsay-app-db`, порт `8088` и secret `playsay-openai` только с чувствительным `api-key`. Модель и reasoning effort являются проверяемой Git-конфигурацией: целевой профиль DEV и PROD для словарных подсказок — `gpt-6-luna` и `medium`. После синхронизации проверьте обе переменные модели и effort в Deployment и версию образа с детским промптом. Проверьте перевод идиомы в контексте, новый пример и ручной ввод при отсутствии подходящего значения. Jenkins job `playsay-vocabulary-service-develop` выполняет идемпотентные `liquibase status/update` на каждом deployable build, собирает `playsay-vocabulary-service` и обновляет `helm-charts/vocabulary-service/values-dev.yaml`. Не добавляйте для vocabulary оптимизацию skip-by-changelog-diff: она может оставить новый namespace/database без таблиц, если первый webhook build не запускал migration. Web и keyboard nginx направляют `/api/vocabulary/**` на ClusterIP `vocabulary-service`; этот location обязан передавать `Upgrade`/`Connection` и увеличенные read/send timeout для authenticated `/api/vocabulary/ws`. Отсутствие OpenAI key не блокирует ручное сохранение карточек. Web UI автоматически запрашивает до трёх уверенных вариантов после ввода слова и позволяет перегенерировать их с пользовательским уточнением и исключением уже показанных переводов. Classroom preview получает до пяти слов через `/api/vocabulary/overview`, подписывается на владельца словаря через `vocabulary.subscribe` и после каждого reconnect повторяет REST recovery; teacher subscription должна fail-closed, если actor не управляет уроком/учеником.

Инцидент release `01.005.00` показал, что совпадение source commit у release/develop не гарантирует применённую schema: production vocabulary pod запускал новый код поверх ledger только до 2026-07-29, и `/api/vocabulary/overview` отвечал `500` из-за отсутствующих таблиц/колонок. Ремедиация, backup и точный applied set зафиксированы в `migrations/ax41/evidence/20260828-release-01.005.00-vocabulary-schema-remediation.md`; последующие promotion обязаны проходить общий schema-convergence gate выше.

После rollout выполните authenticated browser smoke двумя сессиями teacher/student: откройте один classroom, в обеих сессиях раскройте `Словарик → Последние слова`, добавьте слово сначала teacher, затем student и подтвердите появление сверху без reload. Закройте student WebSocket в DevTools, добавьте ещё слово teacher, разрешите reconnect и подтвердите REST-восстановление. Отдельно проверьте, что посторонний teacher получает `403` от `/api/vocabulary/overview` и `error` на `vocabulary.subscribe`; токены и содержимое реального словаря в evidence не сохраняйте.

Dev pod `vocabulary-service` использует проверенный production memory profile: `25m / 384Mi` requests и `500m / 512Mi` limits; JVM явно ограничена `-Xms128m -Xmx256m`. RollingUpdate сохраняет `maxSurge=0`/`maxUnavailable=1`, чтобы single-node dev не запускал две JVM словаря одновременно. Health probes используют `timeoutSeconds=5`, а liveness допускает шесть последовательных сбоев. После rollout проверьте `kubectl -n playsay-dev get pod -l app.kubernetes.io/name=vocabulary-service`, отсутствие роста `restartCount`/`OOMKilled` в `describe pod` и стабильный working set: новый профиль устраняет прежний зазор всего в несколько десятков MiB до лимита `384Mi`, не разрешая JVM занять весь pod limit.

## Sprint 0 Goal

Create a reproducible dev environment:

- Ubuntu 24.04 VPS
- k3s
- Sealed Secrets
- ArgoCD
- Headlamp Kubernetes UI
- Jenkins
- api-gateway backend and React SPA deployed by ArgoCD

In coexist mode on the current VPS, `ingress-nginx` and `cert-manager` are not installed by default. The existing host nginx remains the public entry point for the site, ops UI, and product SPA, and proxies k3s services to local Kubernetes NodePorts.

## Human-Owned Prerequisites

1. Create or choose a VDSina VPS manually:
   - Ubuntu 24.04
   - Amsterdam
   - 2 vCPU / 4 GB RAM / 80 GB NVMe for Sprint 0
   - current dev shape after the 2026-05-24 upgrade: 4 vCPU / 8 GB RAM / 160 GB NVMe / 32 TB traffic
   - key-based `root` SSH access
2. Create GitHub organization or user namespace.
3. Create repositories:
   - `playsay-platform`
   - `playsay-infra`
4. Point DNS records to the VPS:
   - `ops.play-and-say.ru`
   - `online.play-and-say.ru`
   - `key.play-and-say.ru`
5. Create GitHub credentials for Jenkins (see below).

## One-Command Bootstrap

Run from the local `playsay-infra` directory:

```bash
./scripts/bootstrap-dev.sh \
  --ip <server-ip> \
  --domain dev.example.com \
  --email admin@example.com
```

The script:

1. Uses normal SSH config/agent, or a specific key passed by `--ssh-key`.
2. Verifies key-based access to `root@<server-ip>`.
3. Writes `ansible/inventories/dev/hosts.yaml`.
4. Runs Ansible to configure baseline Ubuntu packages, swap, k3s, and node exporter.
5. Copies the infrastructure scripts to `/tmp/playsay-infra-bootstrap` on the VPS.
6. Installs Sealed Secrets, ArgoCD, Headlamp, and Jenkins directly on the VPS using `/etc/rancher/k3s/k3s.yaml`.

By default the script runs in `coexist` mode:

- does not change SSH hardening;
- does not manage UFW/firewall rules;
- does not install Docker;
- does not install ingress-nginx or cert-manager;
- does not bind Kubernetes services to ports 80/443 directly;
- restricts NodePort services to `127.0.0.0/8` during k3s install;
- installs `playsay-public-port-guard.service` to block public access to k3s API/kubelet/flannel technical ports on the public interface;
- binds node exporter to `127.0.0.1:9100`;
- writes only one host nginx file: `/etc/nginx/conf.d/playsay-k8s-dev.conf`.

Use separate subdomains such as `argocd.dev.example.com` and `headlamp.dev.example.com`. Do not pass the existing production site hostname as `--domain`, otherwise nginx server names may overlap.

For ArgoCD to sync the api-gateway application, `playsay-infra` must be pushed to the GitHub URL referenced in `argocd-apps/dev/root-app.yaml`.

For a server that already has Amnezia VPN and a public nginx site, keep the default `coexist` mode:

```bash
./scripts/bootstrap-dev.sh \
  --ip 89.124.113.223 \
  --domain play-and-say.ru \
  --ops-host ops.play-and-say.ru \
  --ops-port 18443 \
  --email admin@example.com
```

This creates nginx server blocks for infrastructure UI and the product SPA:

- `https://ops.play-and-say.ru:18443/headlamp/`
- `https://ops.play-and-say.ru:18443/argocd/`
- `https://ops.play-and-say.ru:18443/jenkins/`
- `https://ops.play-and-say.ru:18443/keycloak/` (Sprint 1 auth)
- `https://ops.play-and-say.ru:18443/victoria-metrics/vmui/` (dev monitoring)
- `https://online.play-and-say.ru`
- `https://key.play-and-say.ru`
- `wss://online.play-and-say.ru/collab/ws` (Sprint 5 collaboration websocket)

The existing `play-and-say.ru` site server block is not overwritten.
The auxiliary `profit-kuban.play-and-say.ru` static vhost is managed separately in `/etc/nginx/conf.d/profit-kuban.conf`; it is not generated by `bootstrap-dev.sh`.

Current dev TLS policy, since 2026-06-03: keep host nginx restricted to TLS 1.2 only for the public site, product SPA, keyboard trainer, auxiliary static vhosts, and ops route. TLS/SNI handshake failures were reported from Russian consumer networks MTS, t2, and MGTS; after disabling TLS 1.3, access recovered from the affected networks. The change was made manually in `/etc/nginx/nginx.conf` and `/etc/letsencrypt/options-ssl-nginx.conf`; backups are `/etc/nginx/nginx.conf.bak.tls12-test-20260603164526` and `/etc/letsencrypt/options-ssl-nginx.conf.bak.tls12-test-20260603164526`. Current validation expects `openssl s_client -tls1_2` to succeed and `openssl s_client -tls1_3` to fail with `protocol version alert`. Do not re-enable TLS 1.3 on dev without a dedicated retest from MTS, t2, and MGTS. Rollback command if TLS 1.3 must be restored for a controlled experiment:

```bash
ssh root@89.124.113.223 '
set -e
cp /etc/nginx/nginx.conf.bak.tls12-test-20260603164526 /etc/nginx/nginx.conf
cp /etc/letsencrypt/options-ssl-nginx.conf.bak.tls12-test-20260603164526 /etc/letsencrypt/options-ssl-nginx.conf
nginx -t
systemctl reload nginx
'
```

TLS mode defaults to `auto`: if `/etc/letsencrypt/live/ops.play-and-say.ru/` exists, nginx uses that certificate; otherwise the script creates a self-signed certificate under `/etc/nginx/playsay-ops/`. Browsers will warn on self-signed certificates, but traffic is encrypted. After DNS is ready, replace it with a Let's Encrypt certificate and rerun the script:

```bash
mkdir -p /var/www/letsencrypt/.well-known/acme-challenge
cat >/etc/nginx/conf.d/playsay-ops-acme.conf <<'EOF'
server {
    listen 80;
    listen [::]:80;
    server_name ops.play-and-say.ru;

    location ^~ /.well-known/acme-challenge/ {
        root /var/www/letsencrypt;
        default_type "text/plain";
        try_files $uri =404;
    }

    location / {
        return 301 https://$host:18443$request_uri;
    }
}
EOF
nginx -t && systemctl reload nginx

certbot certonly \
  --webroot \
  -w /var/www/letsencrypt \
  -d ops.play-and-say.ru \
  --non-interactive \
  --agree-tos \
  --email admin@play-and-say.ru

mkdir -p /etc/letsencrypt/renewal-hooks/deploy
cat >/etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
nginx -t
systemctl reload nginx
EOF
chmod 0755 /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh

./scripts/bootstrap-dev.sh \
  --ip 89.124.113.223 \
  --domain play-and-say.ru \
  --ops-host ops.play-and-say.ru \
  --ops-port 18443 \
  --ops-tls-mode existing \
  --email admin@example.com
```

For `online.play-and-say.ru`, issue a matching Let's Encrypt certificate after the web-app upstream is available:

```bash
mkdir -p /var/www/letsencrypt/.well-known/acme-challenge
certbot certonly \
  --webroot \
  -w /var/www/letsencrypt \
  -d online.play-and-say.ru \
  --non-interactive \
  --agree-tos \
  --email admin@play-and-say.ru

./scripts/bootstrap-dev.sh \
  --ip 89.124.113.223 \
  --domain play-and-say.ru \
  --ops-host ops.play-and-say.ru \
  --ops-port 18443 \
  --ops-tls-mode existing \
  --online-host online.play-and-say.ru \
  --online-tls-mode existing \
  --email admin@example.com
```

For `key.play-and-say.ru`, issue a matching Let's Encrypt certificate after `keyboard-app` has a healthy upstream:

```bash
mkdir -p /var/www/letsencrypt/.well-known/acme-challenge
certbot certonly \
  --webroot \
  -w /var/www/letsencrypt \
  -d key.play-and-say.ru \
  --non-interactive \
  --agree-tos \
  --email admin@play-and-say.ru

./scripts/bootstrap-dev.sh \
  --ip 89.124.113.223 \
  --domain play-and-say.ru \
  --ops-host ops.play-and-say.ru \
  --ops-port 18443 \
  --ops-tls-mode existing \
  --online-host online.play-and-say.ru \
  --online-tls-mode existing \
  --key-host key.play-and-say.ru \
  --key-tls-mode existing \
  --email admin@example.com
```

If you know the Amnezia VPN CIDR or a fixed admin IP, restrict the ops UI:

```bash
./scripts/bootstrap-dev.sh \
  --ip 89.124.113.223 \
  --domain play-and-say.ru \
  --ops-host ops.play-and-say.ru \
  --ops-port 18443 \
  --ops-allow-cidrs 10.8.0.0/24,203.0.113.5/32 \
  --email admin@example.com
```

Current dev decision for Sprint 1: keep `ops.play-and-say.ru:18443` reachable from the network, but protected by Jenkins/ArgoCD/Headlamp logins. Later, after Keycloak is available, evaluate a shared SSO flow through the Play&Say Keycloak realm for a more convenient ops login.

If you want to avoid any nginx changes too:

```bash
./scripts/bootstrap-dev.sh \
  --ip 89.124.113.223 \
  --domain play-and-say.ru \
  --email admin@example.com \
  --no-host-nginx
```

## Public Site and Online App Hostnames

Current DNS/nginx split:

- `play-and-say.ru` stays the public marketing/site host.
- `online.play-and-say.ru` serves the React product SPA from k3s service `web-app`.
- `online.play-and-say.ru/collab/ws` proxies directly to the `collaboration-service` NodePort for Yjs websocket rooms.
- `key.play-and-say.ru` serves the anonymous keyboard trainer with authenticated saved progress from k3s service `keyboard-app`.
- `profit-kuban.play-and-say.ru` serves the one-off static Profit-kuban snapshot from `/var/www/profit-kuban/current` through host nginx only.
- `ops.play-and-say.ru:18443` is reserved for dev infrastructure UI.
- `ops.play-and-say.ru:18443/keycloak/` serves the Sprint 1 Keycloak dev instance.

The login redirect is not only an nginx setting. `online.play-and-say.ru` and `key.play-and-say.ru` must both be present in the Keycloak `playsay-web` client allowed redirect URIs, web origins, and post-logout redirects. The future `play-and-say.ru` login button should start Keycloak auth and return users to `online.play-and-say.ru`.

## Auxiliary Static Site: Profit-kuban

`https://profit-kuban.play-and-say.ru` is an auxiliary static snapshot for ООО «ПРОФИТ». It is intentionally outside k3s, ArgoCD and Play&Say CI/CD, and must not replace or edit the root `play-and-say.ru` server block.

Runtime state on the VPS:

- document root symlink: `/var/www/profit-kuban/current`
- immutable releases: `/var/www/profit-kuban/releases/<timestamp>`
- nginx vhost: `/etc/nginx/conf.d/profit-kuban.conf`
- certificate: `/etc/letsencrypt/live/profit-kuban.play-and-say.ru/`

Redeploy the current local snapshot from the Mac:

```bash
RELEASE="$(date -u +%Y%m%dT%H%M%SZ)"
SSH_KEY="$HOME/.ssh/play_and_say_vps_ed25519"

ssh -i "$SSH_KEY" -o IdentitiesOnly=yes root@89.124.113.223 \
  "mkdir -p /var/www/profit-kuban/releases/$RELEASE"

rsync -az --delete \
  --exclude '.DS_Store' \
  --exclude '.server.pid' \
  --exclude '.server.log' \
  --exclude '.check/' \
  -e "ssh -i $SSH_KEY -o IdentitiesOnly=yes" \
  /Users/evgeniymednov/Documents/Projects/Profit-kuban/ \
  root@89.124.113.223:/var/www/profit-kuban/releases/$RELEASE/

ssh -i "$SSH_KEY" -o IdentitiesOnly=yes root@89.124.113.223 "
set -euo pipefail
chown -R root:www-data /var/www/profit-kuban/releases/$RELEASE
find /var/www/profit-kuban/releases/$RELEASE -type d -exec chmod 0755 {} +
find /var/www/profit-kuban/releases/$RELEASE -type f -exec chmod 0644 {} +
ln -sfn releases/$RELEASE /var/www/profit-kuban/current
nginx -t
systemctl reload nginx
"
```

If the certificate is missing, issue it with webroot challenge after the HTTP exact vhost exists:

```bash
mkdir -p /var/www/letsencrypt/.well-known/acme-challenge
certbot certonly \
  --webroot \
  -w /var/www/letsencrypt \
  -d profit-kuban.play-and-say.ru \
  --non-interactive \
  --agree-tos \
  --email admin@play-and-say.ru
```

Verify after each deploy:

```bash
curl -I http://profit-kuban.play-and-say.ru/
curl -I https://profit-kuban.play-and-say.ru/
curl -I https://profit-kuban.play-and-say.ru/styles.css
curl -I https://profit-kuban.play-and-say.ru/assets/site/logo-full.png
openssl s_client -connect profit-kuban.play-and-say.ru:443 -servername profit-kuban.play-and-say.ru -tls1_2 </dev/null
openssl s_client -connect profit-kuban.play-and-say.ru:443 -servername profit-kuban.play-and-say.ru -tls1_3 </dev/null
```

## Keyboard Trainer

`Play&Say Key` runs as a separate anonymous trainer with authenticated saved progress at `https://key.play-and-say.ru`.

Runtime objects:

- frontend ArgoCD app: `keyboard-app`
- backend ArgoCD app: `keyboard-service`
- frontend service: `keyboard-app.playsay-dev.svc.cluster.local`, dev NodePort `32087`
- backend service: `keyboard-service.playsay-dev.svc.cluster.local`
- backend database: `keyboard`
- backend role/user: `keyboard_app`
- runtime/migration secret: `playsay-keyboard-db`

Bootstrap and secret sync:

```bash
./scripts/sync-keyboard-db-secret.sh
kubectl -n playsay-data get secret playsay-postgres-keyboard
kubectl -n playsay-dev get secret playsay-keyboard-db
kubectl -n jenkins get secret playsay-keyboard-db
```

The source secret `playsay-postgres-keyboard` is used by CloudNativePG declarative role management for `keyboard_app`; the synced `playsay-keyboard-db` secret contains `jdbc-uri`, `username`, and `password` for runtime and Jenkins Liquibase. Do not print secret values.

Anonymous `Play&Say Key` practice now stores error analytics through public keyboard-service routes under `/api/anonymous/**`. The browser sends a local `playsay.key.anonymousDeviceId`; the service stores that device id plus an HMAC hash of IP/User-Agent features and never stores the raw IP as the profile key. For production-like environments, create a Kubernetes Secret such as `playsay-keyboard-anonymous` with key `fingerprint-secret` and set `anonymous.fingerprintSecret.existingSecret` / `anonymous.fingerprintSecret.key` in the keyboard-service Helm values. Do not print the secret value. Dev can run without that Secret using the application fallback, but that is not suitable for production-like privacy isolation.

Current anonymous public API hardening is limited to request validation and payload caps for map sizes/key lengths. Dedicated anti-DDoS/rate limiting for `/api/anonymous/**` remains technical debt before a wider public launch.

Keycloak client wiring is managed by:

```bash
./scripts/configure-keycloak-dev.sh
```

The `playsay-web` public client must allow `https://key.play-and-say.ru/*`, `http://localhost:5175/*`, `http://localhost:4175/*`, and the same `127.0.0.1` origins. The trainer uses Authorization Code + PKCE for saved progress and does not use local password/JWT auth. Anonymous practice uses bundled frontend chord sets and must not call protected `/api/*` endpoints without a token.

Keyboard deploys run through separate downstream Jenkins jobs. For normal pushes, `playsay-platform-dispatch-develop` handles `develop` and `playsay-platform-dispatch-release` handles numeric `release/*`; each triggers only the affected keyboard job. Manual runs can still use the jobs directly with `BRANCH_NAME` and optional `GITHUB_AFTER`:

- `playsay-keyboard-backend-develop`: tests `:keyboard-service` and builds/pushes `ghcr.io/mednov-ai/playsay-keyboard-service`; dev branches also apply dev Liquibase, update `values-dev.yaml`, and wait for dev rollout, while numeric release branches pin the digest in matching `values-prod.yaml`.
- `playsay-keyboard-frontend-develop`: runs `keyboard-app` lint/test/build and builds/pushes `ghcr.io/mednov-ai/playsay-keyboard-app`; dev branches update `values-dev.yaml`, wait for rollout, and browser-smoke dev, while numeric release branches pin the production digest without using dev runtime checks.

Check rollout:

```bash
kubectl -n argocd get application keyboard-service keyboard-app
kubectl -n playsay-dev get deploy,svc,pods -l app.kubernetes.io/name=keyboard-service
kubectl -n playsay-dev get deploy,svc,pods -l app.kubernetes.io/name=keyboard-app
curl -k -I --resolve key.play-and-say.ru:443:89.124.113.223 https://key.play-and-say.ru/
curl -k -I --resolve key.play-and-say.ru:443:89.124.113.223 https://key.play-and-say.ru/healthz
```

Expected unauthenticated browser behavior: the trainer screen is visible without a blocking Play overlay; inline Play/Space starts a centered blocking `3 -> 2 -> 1` countdown, typing is ignored during countdown, and completed guest sessions are submitted best-effort to `/api/anonymous/training/results` while the local session continues even if that request fails. The typing strip is a visually obvious two-line focus area with natural in-chord letter spacing and visible gaps only for real spaces; its visible capacity follows measured line width and must not overflow on a 13-inch MacBook-class viewport. If typing stops for more than 3 seconds during a running session, a centered pause/resume overlay appears and Space resumes the same session; Esc exits countdown or paused session focus back to the normal non-blocking trainer interface. After 2 anonymous completions the app softly asks for a display name and stores it in the anonymous profile; after 5 anonymous completions the app shows a soft registration prompt; the sign-in action sends the user through Keycloak and callback returns to `https://key.play-and-say.ru/auth/callback`. Laptop smoke should verify that a full 13-inch class browser viewport has no document-level vertical scroll and the virtual keyboard is centered near edge-to-edge.

## Object Storage

Dev material assets use S3-compatible object storage. The ArgoCD app is `minio`, deployed to namespace `storage` from `helm-charts/minio`.

Current dev shape:

- service: `minio.storage.svc.cluster.local:9000`;
- bucket used by `api-gateway`: `playsay-material-assets`;
- credentials secret: `playsay-object-storage`, copied into namespaces `storage` and `playsay-dev`;
- MinIO is not exposed through host nginx or a public NodePort.

Create or refresh the object-storage secret without printing values:

```bash
./scripts/sync-object-storage-secret.sh
```

The script creates `playsay-object-storage` in namespace `storage` if missing, then copies it to `playsay-dev`. For staging/prod or managed S3-compatible storage, keep the backend contract and change only Helm values/secret values:

- `PLAYSAY_STORAGE_PROVIDER=s3`
- `PLAYSAY_S3_ENDPOINT`
- `PLAYSAY_S3_REGION`
- `PLAYSAY_S3_BUCKET`
- `PLAYSAY_S3_ACCESS_KEY`
- `PLAYSAY_S3_SECRET_KEY`
- `PLAYSAY_S3_PATH_STYLE_ACCESS`
- `PLAYSAY_S3_CREATE_BUCKET`

`api-gateway` streams private material assets through `/api/materials/{materialId}/assets/{assetId}/content`; browsers never need direct MinIO access. YouTube relay thumbnails are stored by `media-service` into the same bucket using the same `playsay-object-storage` secret, while `api-gateway` creates/reuses the `material_asset` row. Legacy `data:image` material assets are intentionally not supported after the MinIO migration.

Check object storage state:

```bash
kubectl -n argocd get application minio
kubectl -n storage get pods,pvc,svc
kubectl -n playsay-dev get secret playsay-object-storage
```

## Payment Service

Sprint 8 adds a separate `payment-service` Spring Boot app in namespace `playsay-dev`.

Runtime wiring:

- ArgoCD app: `payment-service`
- Kubernetes service: `payment-service.playsay-dev.svc.cluster.local`
- api-gateway env:
  - `PLAYSAY_PAYMENT_SERVICE_BASE_URL`
  - `PLAYSAY_PAYMENT_SERVICE_TOKEN`
- payment-service env:
  - `PLAYSAY_PAYMENT_SERVICE_TOKEN`
  - `PLAYSAY_PAYMENT_PROVIDER`
  - `PLAYSAY_PAYMENT_PUBLIC_BASE_URL`
  - `PLAYSAY_YOOKASSA_API_URL`
  - `PLAYSAY_YOOKASSA_SHOP_ID`
  - `PLAYSAY_YOOKASSA_SECRET_KEY`

The base Helm chart keeps `paymentService.provider: disabled` so a new environment can roll out before YooKassa credentials are created. Dev `values-dev.yaml` uses `paymentService.provider: yookassa`; the `playsay-payment` secret in `playsay-dev` must therefore contain `service-token`, `yookassa-shop-id`, and `yookassa-secret-key` before syncing `payment-service`.

For an internal-only disabled-provider smoke, create only the shared service token without printing values:

```bash
kubectl -n playsay-dev create secret generic playsay-payment \
  --from-literal=service-token="$(openssl rand -base64 32)" \
  --dry-run=client -o yaml | kubectl apply -f -
```

To enable or rotate sandbox payments, create or update the same `playsay-payment` secret with YooKassa test credentials:

```bash
kubectl -n playsay-dev create secret generic playsay-payment \
  --from-literal=service-token="$(openssl rand -base64 32)" \
  --from-literal=yookassa-shop-id="<test-shop-id>" \
  --from-literal=yookassa-secret-key="<test-secret-key>" \
  --dry-run=client -o yaml | kubectl apply -f -
```

Then set `helm-charts/payment-service/values-dev.yaml`:

```yaml
paymentService:
  provider: yookassa
```

and deploy through the normal Jenkins -> GHCR -> playsay-infra -> ArgoCD path. YooKassa does not have universal public test credentials; use the test shop credentials issued in the YooKassa merchant cabinet. Do not commit or print the secret values.

The YooKassa merchant cabinet notification URL for dev is:

```text
https://online.play-and-say.ru/api/payment-webhooks/yookassa
```

Keep this URL in YooKassa test settings when rotating credentials; Play&Say does not create YooKassa webhooks automatically.

Because `api-gateway` and `payment-service` read `playsay-payment` keys as environment variables, Kubernetes does not update already-running pods after secret creation or rotation. After creating or rotating this secret, roll both deployments so they pick up the new values:

```bash
kubectl -n playsay-dev rollout restart deployment/api-gateway deployment/payment-service
kubectl -n playsay-dev rollout status deployment/api-gateway
kubectl -n playsay-dev rollout status deployment/payment-service
```

Check payment state:

```bash
kubectl -n argocd get application payment-service
kubectl -n playsay-dev get deploy,svc,pods -l app.kubernetes.io/name=payment-service
kubectl -n playsay-dev get secret playsay-payment
```

## Registration And Email Services

Custom email registration is split into two Spring Boot apps in namespace `playsay-dev`:

- `registration-service`: public registration state machine, pending token storage, managed-student invite storage/token exchange, Keycloak user activation, and password reset email-code state machine for active Keycloak users.
- `email-service`: transactional email DB-template rendering and Mailjet Send API v3.1 integration over HTTPS. SMTP remains a fallback provider option; Spring Mail SMTP healthcheck is disabled by default, so readiness follows the service process rather than provider network health.

The public registration facade is `api-gateway`; it must forward the resolved browser client address to `registration-service` so the service's per-IP rate limiter is not applied to one shared gateway/ingress IP. `registration-service` still falls back to the direct remote address for local/internal calls.

Runtime wiring:

- ArgoCD apps: `registration-service`, `email-service`
- Kubernetes services:
  - `registration-service.playsay-dev.svc.cluster.local`
  - `email-service.playsay-dev.svc.cluster.local`
- api-gateway env:
  - `PLAYSAY_REGISTRATION_SERVICE_BASE_URL`
  - `PLAYSAY_REGISTRATION_SERVICE_TOKEN`
  - `PLAYSAY_USER_DATA_SERVICE_TOKEN`
  - `PLAYSAY_AI_TUTOR_SERVICE_BASE_URL`
  - `PLAYSAY_VOCABULARY_SERVICE_BASE_URL`
  - `PLAYSAY_KEYBOARD_SERVICE_BASE_URL`
  - `PLAYSAY_EMAIL_SERVICE_BASE_URL`
  - `PLAYSAY_EMAIL_SERVICE_TOKEN`
  - `PLAYSAY_EMAIL_MAILJET_WEBHOOK_USERNAME`
  - `PLAYSAY_EMAIL_MAILJET_WEBHOOK_PASSWORD`
  - `PLAYSAY_PUBLIC_APP_URL`
  - `PLAYSAY_CHAT_EMAIL_INITIAL_DELAY` (default `PT2M`)
  - `PLAYSAY_CHAT_EMAIL_COOLDOWN` (default `PT10M`)
  - `PLAYSAY_CHAT_EMAIL_POLL_DELAY_MS` (default `30000`)
  - `PLAYSAY_CHAT_EMAIL_RETRY_DELAYS` (default `PT1M,PT5M,PT15M`)
Production registration-service email links use `PLAYSAY_REGISTRATION_PUBLIC_BASE_URL=https://online.honeyschool.ru` for confirmation and password reset. Dev retains its dev origin. Deliver this setting through a numeric GitOps hotfix; verify fresh confirmation/reset links and the runtime variable. Already sent messages and saved email-log replay retain their original URLs. Roll back the setting through GitOps.

- registration-service env:
  - `PLAYSAY_REGISTRATION_SERVICE_TOKEN`
  - `PLAYSAY_REGISTRATION_PUBLIC_BASE_URL`
  - `PLAYSAY_REGISTRATION_PASSWORD_RESET_CODE_TTL_MINUTES` (default `15`)
  - `PLAYSAY_REGISTRATION_PASSWORD_RESET_MAX_ATTEMPTS` (default `5`)
  - `PLAYSAY_KEYCLOAK_BASE_URL`
  - `PLAYSAY_KEYCLOAK_REALM`
  - `PLAYSAY_KEYCLOAK_STUDENT_TOKEN_CLIENT_ID` (default `playsay-web`)
  - `PLAYSAY_KEYCLOAK_ADMIN_CLIENT_ID`
  - `PLAYSAY_KEYCLOAK_ADMIN_CLIENT_SECRET`
  - `PLAYSAY_EMAIL_SERVICE_BASE_URL`
  - `PLAYSAY_EMAIL_SERVICE_TOKEN`
- email-service env:
  - `PLAYSAY_EMAIL_DELIVERY_PROVIDER`
  - `PLAYSAY_EMAIL_SERVICE_TOKEN`
  - `PLAYSAY_EMAIL_FROM_ADDRESS`
  - `PLAYSAY_EMAIL_FROM_NAME`
  - `PLAYSAY_EMAIL_SMTP_HOST`
  - `PLAYSAY_EMAIL_SMTP_PORT`
  - `PLAYSAY_EMAIL_SMTP_USERNAME`
  - `PLAYSAY_EMAIL_SMTP_PASSWORD`
  - `PLAYSAY_EMAIL_SMTP_AUTH`
  - `PLAYSAY_EMAIL_SMTP_STARTTLS`
  - `PLAYSAY_EMAIL_SMTP_HEALTH_ENABLED` (default `false`)
  - `PLAYSAY_EMAIL_UNISENDER_API_BASE_URL`
  - `PLAYSAY_EMAIL_UNISENDER_USER_ID`
  - `PLAYSAY_EMAIL_UNISENDER_API_KEY`
  - `PLAYSAY_EMAIL_UNISENDER_WEBHOOK_URL`
  - `PLAYSAY_EMAIL_MAILJET_API_BASE_URL`
  - `PLAYSAY_EMAIL_MAILJET_API_KEY`
  - `PLAYSAY_EMAIL_MAILJET_SECRET_KEY`
  - `PLAYSAY_EMAIL_MAILJET_ENVIRONMENT`
  - `PLAYSAY_EMAIL_MAILJET_WEBHOOK_URL`
  - `PLAYSAY_EMAIL_MAILJET_WEBHOOK_USERNAME`
  - `PLAYSAY_EMAIL_MAILJET_WEBHOOK_PASSWORD`
  - `PLAYSAY_EMAIL_REPLAY_ENCRYPTION_KEY` (base64-encoded 32-byte AES key; secret)
  - `PLAYSAY_EMAIL_DEFAULT_REPLAY_TTL` (default `PT72H`)
  - `PLAYSAY_EMAIL_PROVIDER_TRACKING_TTL` (default `PT72H`)
  - `PLAYSAY_EMAIL_PROVIDER_RECONCILE_WINDOW` (default `PT5M`)
  - `PLAYSAY_EMAIL_PROVIDER_RECONCILE_OVERLAP` (default `PT1M`)
  - `PLAYSAY_EMAIL_PROVIDER_RECONCILE_POLL_MS` (default `30000`; polls an active async dump, while completed reconciliation windows advance every five minutes)
  - `PLAYSAY_EMAIL_WEBHOOK_CHECK_MS` (default `3600000`)

Run or rerun Keycloak bootstrap after this change:

```bash
./scripts/configure-keycloak-dev.sh
```

It creates/updates the confidential Keycloak client `playsay-registration-service`, assigns its service account the required `realm-management` roles for user lookup/update/delete and role reads, enables direct access grants on the public `playsay-web` client for server-side managed-student invite exchange, and writes `keycloak-client-id`, `keycloak-client-secret` plus a stable randomly generated `service-token` into Kubernetes secret `playsay-registration` in namespace `playsay-dev`. Re-running the script preserves an existing service token. Secret values are not printed. The same `service-token` is mounted into `api-gateway`, `registration-service`, `ai-tutor-service`, `vocabulary-service` and `keyboard-service` for internal user-management/data-purge calls only; it must never be exposed to the SPA.

On DEV with Keycloak 26.8.2 the confidential registration client needs the built-in `kc-admin-api` default client scope for its existing realm-management roles. After an identity image upgrade, run the narrow reconciliation from the merged infra revision on the DEV guest and verify public registration, confirmation and password reset. The issuer check ties the operation to the DEV realm. This operation can be repeated without restarting workloads.

```bash
set -e
test "$(hostname -s)" = playsay-dev
kc_ip=$(sudo -n kubectl -n keycloak get service keycloak -o jsonpath='{.spec.clusterIP}')
sudo -n env KUBECONFIG=/etc/rancher/k3s/k3s.yaml KEYCLOAK_INSECURE_TLS=false \
  KEYCLOAK_URL="http://$kc_ip/keycloak" ./scripts/configure-keycloak-dev.sh --registration-admin-scope-only
```

Production keeps the existing client and secret. Before accepting a release that enables public registration, reconcile and verify only its required service-account role mappings from the production guest:

```bash
./scripts/configure-keycloak-prod-registration.sh
```

The production script is idempotent, does not rotate credentials or create users, and fails unless exactly one existing registration client and `realm-management` client are present. It grants only `view-users`, `manage-users`, and `view-realm`, then reads the mappings back before reporting success.

When promoting the DEV Keycloak 26.8.2 image to production, verify the built-in
`kc-admin-api` scope after the Keycloak schema and issuer have converged. On
the production guest, run the reviewed release copy of
`scripts/configure-keycloak-prod-registration.sh --registration-admin-scope-only`.
This mode checks the production issuer and the existing confidential registration
client, attaches the existing scope as a default when missing, and reads the mapping
back. A missing built-in scope or failed readback blocks registration acceptance.
Verify the service account can perform a bounded read through Admin REST.
Exercise registration, confirmation and password reset with disposable DEV identities.

Mailjet uses one primary login with isolated API keys and sending domains:

- production primary API key: sender `Honey School <no-reply@honey.school>` and callback `https://online.honey.school/api/webhooks/mailjet`;
- dev subaccount `Honey School Dev`: sender `Honey School <no-reply@dev.honey.school>` and callback `https://dev.online.honey.school/api/webhooks/mailjet`.

Validate each sending domain under its own API key. Production uses the existing root verification/SPF/DKIM records. Dev must publish the exact Mailjet-generated verification TXT plus SPF/DKIM below `dev.honey.school`; never replace the production `mailjet._domainkey.honey.school` value with a dev key. The public webhook uses HTTPS Basic Auth and the gateway exchanges it for the existing internal email-service token. Generate URL-safe webhook credentials and keep all values outside Git and command output.

Create or patch `playsay-email` in each environment before syncing `email-service`, `registration-service` and `api-gateway`. Preserve the existing service token and replay encryption key. The following names are placeholders only; inject their values through a no-echo shell or the operator's secret workflow:

```bash
read -r -p "Mailjet API key: " MAILJET_API_KEY
read -r -s -p "Mailjet secret key: " MAILJET_SECRET_KEY
printf '\n'
read -r -s -p "Mailjet webhook password: " MAILJET_WEBHOOK_PASSWORD
printf '\n'

kubectl -n playsay-dev patch secret playsay-email --type merge --patch-file /dev/stdin <<EOF
{"stringData":{"from-address":"no-reply@dev.honey.school","mailjet-api-key":"$MAILJET_API_KEY","mailjet-secret-key":"$MAILJET_SECRET_KEY","mailjet-webhook-username":"playsay-mailjet-dev","mailjet-webhook-password":"$MAILJET_WEBHOOK_PASSWORD"}}
EOF

unset MAILJET_API_KEY MAILJET_SECRET_KEY MAILJET_WEBHOOK_PASSWORD
```

For production, repeat the same patch against namespace `playsay-prod`, use `from-address=no-reply@honey.school` and webhook username `playsay-mailjet-prod`, and read credentials from the primary Mailjet API key rather than the dev subaccount. Never copy the dev key into prod or the primary key into dev.

For an existing dev secret, add the replay key only if it is absent; do not rotate it while unexpired replay snapshots may still be resent:

```bash
if ! kubectl -n playsay-dev get secret playsay-email -o jsonpath='{.data.replay-encryption-key}' | grep -q .; then
  REPLAY_SECRET_VALUE="$(openssl rand -base64 32)"
  REPLAY_SECRET_DATA="$(printf '%s' "$REPLAY_SECRET_VALUE" | base64 | tr -d '\n')"
  kubectl -n playsay-dev patch secret playsay-email --type merge -p "{\"data\":{\"replay-encryption-key\":\"$REPLAY_SECRET_DATA\"}}"
fi
```

The environment Helm values set `PLAYSAY_EMAIL_DELIVERY_PROVIDER=mailjet-api`, the environment label and exact callback URL. `email-service` sends one rendered message through `/v3.1/send`, stores Mailjet `MessageID`, tags it with delivery/attempt/environment metadata, registers grouped Event API version 2 callbacks hourly and reconciles unfinished messages through `/v3/REST/message/{MessageID}`. `sent` means destination SMTP acceptance and maps to `DELIVERED`; `open`, `click`, hard/soft bounce, blocked, spam and unsubscribe remain factual provider statuses. `SOFT_BOUNCED` is non-terminal; `BLOCKED` is terminal and cannot be resent automatically. Historical `UNISENDER_API` rows remain readable during and after the switch. Remove the old Unisender secret only after the production canary and a 24-hour observation window.

The Helm deployment mounts credentials only for the selected delivery provider. A Mailjet environment must not require placeholder SMTP or Unisender keys, and the selected provider's credential references remain mandatory so a missing key fails before application startup.

After rollout, sign in as `ADMIN` and open workspace section **Письма**. Confirm that a non-admin profile has no such section and receives `403` from `/api/admin/email-deliveries`. The admin log must show local status separately from provider status, auto-refresh about every 30 seconds, show attempt history without email body/provider credentials, and enable resend only for an eligible failed/expired record. Verify webhook and reconciliation without printing payloads or credentials:

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev logs deploy/email-service --since=20m | grep -E 'reconciliation|webhook|delivery'
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev get pods -l app.kubernetes.io/name=email-service
```

Email texts are not hardcoded in code. `email-service` Liquibase creates and seeds app PostgreSQL table `email_templates` with active FreeMarker templates:

- `registration-confirmation` in `ru`, `en`, `de`, `fr`
- `password-reset-code` in `ru`, `en`, `de`, `fr`
- `lesson-reminder-30m` in `ru`, `en`, `de`, `fr`
- `lesson-rescheduled` in `ru`, `en`, `de`, `fr`
- `chat-unread-digest` in `ru`, `en`, `de`, `fr`

Template rows contain `subject_template`, `text_template`, `html_template`, `version`, `enabled`, timestamps. Runtime rendering falls back to `ru` only if a localized row is missing. Edit rows carefully in DB or add a new Liquibase changeset; keep required model variables (`confirmationUrl`, `code`, `expiresMinutes`) intact.

Do not commit or print email provider credentials. After creating or rotating `playsay-registration` or `playsay-email`, restart the affected deployments so env vars are refreshed:

```bash
kubectl -n playsay-dev rollout restart deployment/api-gateway deployment/registration-service deployment/email-service deployment/ai-tutor-service deployment/vocabulary-service deployment/keyboard-service
kubectl -n playsay-dev rollout status deployment/registration-service
kubectl -n playsay-dev rollout status deployment/email-service
```

Check registration/email state:

```bash
kubectl -n argocd get application registration-service email-service
kubectl -n playsay-dev get deploy,svc,pods -l app.kubernetes.io/name=registration-service
kubectl -n playsay-dev get deploy,svc,pods -l app.kubernetes.io/name=email-service
kubectl -n playsay-dev get secret playsay-registration playsay-email
```

Registration rate limits use a 1-hour window; dev currently allows 20 attempts per normalized email and 30 attempts per resolved client address. If `/api/registration/start` returns `429`, first check whether it is a real per-email/per-client limit or a proxy-address issue:

```bash
kubectl -n playsay-dev logs deploy/api-gateway --since=30m | grep 'registration-service request failed'
kubectl -n playsay-dev logs deploy/registration-service --since=30m | grep -E '429|Too Many Requests|Rate'
```

A healthy gateway forwards `X-Forwarded-For` to `registration-service`; a shared gateway/ingress IP must not be the only address used for public registration rate limits. A rollout restart clears the in-memory limiter, but treat it as a temporary dev relief only. If an earlier email-provider outage created a disabled Keycloak user without a pending registration row, retrying `/register` for that email should create a fresh pending token and send a new confirmation email instead of silently returning `CHECK_EMAIL`.

Public registration acceptance is a disposable-account flow, not an HTTP-page smoke. It uses the external Playwright installation and a random temporary mailbox, prints only a run id, origin and coarse stages, verifies `start → email → confirm → repeat confirm safely → first OIDC password sign-in with STUDENT → PASSWORD_RESET_REQUEST → PASSWORD_RESET_EMAIL → PASSWORD_RESET_CONFIRM → PASSWORD_RESET_SIGN_IN`, proves the old password is rejected and the new password signs in, removes the synthetic identity through the registration-service-owned internal lifecycle, and deletes the mailbox. Cleanup failure fails acceptance. Never reuse a learner/owner address, print the confirmation/reset link or code, retain the mailbox body, or put email/password/token/subject in evidence.

Run dev acceptance from the trusted operator workspace after the web and registration-service ArgoCD applications are `Synced/Healthy`:

```bash
cd playsay-platform
node scripts/smoke/registration-e2e-smoke.mjs
```

The smoke defaults to `https://dev.online.honey.school`, canonical dev issuer, `playsay-dev`, and the current AX41 SSH route. Before a release, also verify a desktop plus phone viewport, all four locale resource structures, keyboard submit/focus, field `aria-invalid`/`aria-describedby`, the Keycloak forgot link with valid and invalid login input, non-color password statuses, exactly one start request, current return-host allow/deny tests, registration-service tests and the web production build.

After a separate production authorization and GitOps promotion, run the same disposable journey once from each supported production online origin. The cleanup route changes only to the production guest/namespace; secret values remain inside the remote shell:

```bash
PLAY_SAY_REGISTRATION_SMOKE_WEB_BASE_URL=https://online.honey.school \
PLAY_SAY_REGISTRATION_SMOKE_AUTH_ISSUER=https://ops.honey.school/keycloak/realms/playsay \
PLAY_SAY_REGISTRATION_SMOKE_SSH_HOST=playsay@10.60.0.20 \
PLAY_SAY_REGISTRATION_SMOKE_NAMESPACE=playsay-prod \
node scripts/smoke/registration-e2e-smoke.mjs

PLAY_SAY_REGISTRATION_SMOKE_WEB_BASE_URL=https://online.honeyschool.ru \
PLAY_SAY_REGISTRATION_SMOKE_AUTH_ISSUER=https://ops.honey.school/keycloak/realms/playsay \
PLAY_SAY_REGISTRATION_SMOKE_SSH_HOST=playsay@10.60.0.20 \
PLAY_SAY_REGISTRATION_SMOKE_NAMESPACE=playsay-prod \
node scripts/smoke/registration-e2e-smoke.mjs
```

Use only coarse stages when diagnosing a failure: `CLIENT_VALIDATION_BLOCKED`, `REQUEST_ROUTING`, `REGISTRATION_SERVICE`, `KEYCLOAK_MUTATION`, `EMAIL_DELIVERY`, `CONFIRMATION`, `OIDC_SIGN_IN`, `PASSWORD_RESET_REQUEST`, `PASSWORD_RESET_EMAIL`, `PASSWORD_RESET_CONFIRM`, `PASSWORD_RESET_SIGN_IN`. The Keycloak forgot link must derive only an exact allowlisted application origin from the current OIDC `redirect_uri`, preserve `.ru`/`.school` continuity, and transfer only a complete valid email. Password-reset service diagnostics are restricted to `event=password_reset_request outcome=CODE_SENT|COOLDOWN|ACCOUNT_NOT_ACTIVE|EMAIL_DELIVERY_FAILED`; the failure event may include only the exception class. A bounded read-only check is:

```bash
kubectl -n playsay-dev logs deploy/registration-service --since=30m | grep 'event=password_reset_request outcome='
```

The password change itself and the lesson email code have their own events. Read them the same way in the target environment:

```bash
kubectl -n playsay-dev logs deploy/registration-service --since=30m | grep 'event=password_reset outcome='
kubectl -n playsay-dev logs deploy/api-gateway --since=30m | grep 'event=lesson_email_code outcome='
```

The reset outcomes are `PASSWORD_CHANGED`, `RATE_LIMITED`, `PASSWORD_POLICY`, `CODE_USED`, `CODE_INVALID`, `CODE_EXPIRED`, `ATTEMPTS_EXHAUSTED` and `ACCOUNT_NOT_ACTIVE`; the visitor sees the last four as one invalid-code answer. The lesson outcomes are `RATE_LIMITED`, `COOLDOWN`, `NOT_ELIGIBLE`, `IDENTITY_LOOKUP_FAILED`, `EMAIL_DELIVERY_FAILED` and `CODE_SENT`; the two failure outcomes may include only the exception class. The visitor sees the same answer for all of them, so a report of a missing email starts from this event. `CODE_SENT` means that email-service accepted the message, not that it was delivered.

Correlate only the run timestamp with gateway/registration/email/Keycloak health and Mailjet delivery status; never add email, username, subject, reset code/hash, password, URL, provider identifier/body, secret or exception message to the event. A `CLIENT_VALIDATION_BLOCKED` result means no start request was sent. A successful page load or healthy pod does not satisfy registration acceptance.

For a password-recovery hotfix, accept the exact `develop` source on dev first, merge both platform and infra changes, and create the next unused fixed-width numeric release. The candidate includes the reviewed Keycloak theme desired state and rebuilds only affected platform modules. After the normal pre-release backup and manual migration gate, promote only the `ready` numeric infra branch through ArgoCD. If the hotfix regresses only form validation/presentation or login-link continuity, return the production web/Keycloak desired state to the previous numeric release through GitOps. If password-reset state, email dispatch or Keycloak mutation regresses, roll back registration-service as well. Re-run the retained valid/invalid link/form tests and disposable reset smoke after rollback; never restore protected legacy origins as a shortcut.

Managed-student invite smoke:

1. Sign in as `teacher-demo`, create a managed student from the schedule participant picker, create a lesson with that student, then use the lesson copy-links action.
2. Open the returned `/join#ABC123` style link in a clean browser context. The fragment is a 6-character manual-entry invite code and must not be sent as a `?token=` query parameter; the SPA must read and clear it, call `/api/student-invites/consume`, store the returned Keycloak token set, and redirect to `/lessons/{lessonId}/classroom` without showing the Keycloak login form.
3. Reopen the same invite link in another clean context; it must fail as already consumed or invalid.

### Student planned-lesson visibility regression

Run after the exact candidate web image has passed scoped tests and rolled out to the authorized environment. Use isolated disposable teacher/student accounts and record only sanitized outcomes; do not reuse learner data or repair roster with SQL.

1. Keep the student's schedule open. As its authorized teacher, create an assigned lesson for tomorrow. Verify the student's planned card appears after schedule notification/recovery before either actor enters the classroom.
2. Wait through several clock updates, reload the student page, then reconnect after a missed schedule update. The future card must remain visible on desktop and mobile; join must remain unavailable. A direct classroom/room-token attempt must still enforce the existing server admission policy.
3. Create a lesson inside the opening window. Confirm it is visible while SCHEDULED, then start it as the teacher and join as the student. The same card updates without duplication. Reschedule it into the future: the classroom closes and the planned card remains.
4. Cancel, complete or delete disposable lessons and recover the schedule; confirm they leave the student's current list. Remove a fixture student from the roster and verify its next snapshot excludes the lesson; a second unrelated student must never see it. Teacher/admin archive behavior stays unchanged.
5. Keep deadline regression automated: before server-clock synchronization do not prune using device time; accepted extensions remain visible until the exact effective cutoff. Preserve the existing stale-revision reconciliation and admission checks.
6. Remove only the task's disposable fixtures through existing account/application cleanup procedures. Report UI/card, admission, actual media join and physical-device acceptance separately. Production acceptance must use fresh accounts on both supported online origins after GitOps promotion, mandatory schema convergence and current security gates.

### Near-term lesson creation and schedule visibility acceptance

Run on the exact authorized DEV web image after its source, immutable digest and ArgoCD revision are verified. Use disposable teacher/student accounts with an explicit authorized roster; retain sanitized results and remove only task-created lessons, application profiles and identity accounts through their existing APIs.

1. Keep the assigned student's schedule open. In the teacher's normal assignment wizard, select the current local date/minute, the default 45-minute duration and that student. Submit once without first creating a future lesson or rescheduling it. Verify HTTP 201 and the exact selected start/end with planned status.
2. Verify the new lesson is returned in both authorized schedule snapshots and rendered in both lists. Wait through clock updates, reload both pages and verify the same card remains visible without classroom entry or duplication.
3. Repeat for ten minutes ahead, retaining the same student, duration and material selection. Verify the selected interval is not shifted, both cards remain visible after reconnect and the mobile schedule has no horizontal overflow.
4. Keep creation separate from classroom start/admission; visible planned cards do not grant room credentials. Cover native duration validation in automation: 45 minutes and 35/55-minute adjustment results must permit submission within the existing 10–180-minute bounds.
5. Record current-runtime checks separately from a locally overlaid candidate and from post-rollout acceptance. A browser-only candidate overlay may verify a local bundle against DEV APIs but does not prove the deployed image or published develop integration. Record source-to-develop mapping and regressions as required by the hotfix integration gate; existing dependency exceptions must explicitly cover the candidate before image publication.

### Schedule reschedule and classroom/email smoke

Run this after `api-gateway`, `email-service`, and `web-app` have all rolled out. Use the existing `teacher-demo` and `student-demo` browser profiles; do not repair lesson state with SQL.

1. As `teacher-demo`, create or open a lesson more than 10 minutes in the future. The card and header must say it is planned, must not show a live/join action, and the preparation page must show the exact access-opening time while still allowing material preparation.
2. Open `/lessons/{lessonId}/classroom` directly. The SPA must return to the schedule with a localized explanation; the API `/start` must return localized `409` for the owning teacher, while an unrelated user still sees `404`.
3. From the lesson card menu choose the localized “change date and time” action. Confirm the dialog shows the assigned students and, for a recurring lesson, says only the selected occurrence changes. Save an actually different future time.
4. Confirm the card changes immediately, the other occurrences remain unchanged, and the open classroom (if one was deliberately prepared inside the window before a second transfer) closes with the reschedule explanation.
5. Confirm one `LESSON_RESCHEDULED` queue row per assigned student and rebuilt `LESSON_START_30M` rows. A student without email must become `SKIPPED`; a provider failure must become `FAILED` without reverting the lesson time. A second transfer before dispatch must cancel the older unsent reschedule row.
6. Confirm the received `lesson-rescheduled` message is in the recipient locale and contains the lesson title, old and new local times, teacher, and lesson link. Check `email-service` logs for the delivery outcome without printing provider credentials.
7. Enter a lesson during `start - 10m .. end + 10m` in Chromium and WebKit as teacher and student. After pre-join, both participants must remain connected; outside the window neither role receives a LiveKit token.

Read-only queue verification on the VPS (replace the UUID, do not paste credentials):

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-data exec playsay-postgres-1 -c postgres -- \
  psql -d playsay -c "select reminder_type, recipient_role, status, due_at, previous_scheduled_start, previous_scheduled_end, scheduled_start_snapshot, scheduled_end_snapshot from lesson_email_reminder where lesson_id = '<lesson-uuid>' order by created_at;"
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev logs deploy/email-service --since=15m | grep -E 'lesson-rescheduled|delivery|provider'
```

For the known lesson `19.07.2026 10:00–10:45 Europe/Moscow`, saving the same time through this dialog is the supported repair for an erroneous early `IN_PROGRESS`: expect `SCHEDULED`, cleared actual timestamps, and rebuilt start reminders, but no `LESSON_RESCHEDULED` email because the time did not actually change. Verify email delivery with an actual reschedule of a disposable smoke lesson instead.

### Chat delivery and offline email smoke

Production `release/01.006.07` enables environment-local Web Push and unread-based PT2M/PT30M email timing with the mixed-role chat and tools-rail hotfix. Operational rollout checks passed on both public origins; owner-assisted browser/inbox acceptance remains open. In particular, the dev Mailjet timing canary was accepted but temporarily deferred by the provider, so local `SENT` must not be presented as mailbox delivery. Delivery evidence and rollback to `release/01.006.06` are recorded in `migrations/ax41/evidence/20260903-release-01.006.07-chat.md`.

Deploy in the order `email-service` (template migration), `api-gateway` (chat migration/queue), then `web-app`. The current presence contract assumes one `api-gateway` replica; do not scale it horizontally until chat presence is moved to a shared broker.

Browser chat notifications are an explicit opt-in Web Push path independent of email eligibility. The chart keeps `chatPush.enabled=false` by default. Each environment may enable it only after the P-256 private key and a `mailto:` or HTTPS subject exist as keys `private-key` and `subject` in the environment-local `playsay-chat-push` Secret. Run the reviewed `scripts/provision-chat-push-secret.py --namespace playsay-dev --subject https://dev.online.honey.school` on the dev guest, or use `playsay-prod` and `https://online.honey.school` on the production guest, with the matching privileged kubeconfig. It requires Python 3 with cryptography and kubectl, preserves an existing key, fails closed on lookup/incomplete-secret errors, and outputs only the matching public key. Put that public key in the matching environment values and enable push through GitOps. Never print, commit, reuse across environments, or expose the private key through capability responses. A VAPID key rotation requires a separately approved replacement of Secret and public value together, rolling out `api-gateway`, and asking users to disable and enable notifications again because existing browser subscriptions are bound to the old application-server key.

1. Open the same teacher/student dialog in two authenticated browser profiles. A new outgoing message must move from one grey check after REST save to two grey checks after delivery and two orange checks after the recipient opens the dialog.
2. Close every Play&Say tab for the recipient, send several short messages within two minutes, and confirm only one `chat_email_digest` row remains `PENDING` with all message links.
3. Confirm one localized `chat-unread-digest` email arrives after the two-minute grace period. It must show the message count and sender name, contain no message body, and open `/?chat=<conversationId>` or `/?chat=open`.
4. Send more messages after the first email. The next due time is `max(first new message + 2 minutes, last successful sent_at + 30 minutes)`; a healthy scheduler sends within the following 30-second poll. Without new messages there must be no repeat at all. Existing pending batches respect the new cooldown; historical messages are not backfilled.
5. Repeat with the recipient reading before `due_at`: the digest becomes `SKIPPED`. Merely returning online or keeping a hidden tab/socket connected does not suppress unread email. A recipient without email is also `SKIPPED`; provider errors retry with the configured 1/5/15-minute backoff and eventually become `FAILED` without losing chat messages. Message persistence and digest enqueue are one transaction, and digest dispatch transactions are isolated per recipient.
6. With notifications disabled in chat, confirm the browser does not request permission. Enable them from the chat bell and confirm the authenticated `GET /api/chat/push/capability` returns `available` and the public key, followed by one active subscription for that account. Permission denial must leave chat and email usable and show the localized denied state with browser-settings guidance. Missing configuration shows unavailable with retry, never a silently inert action. Repeat acceptance on both `online.honey.school` and `online.honeyschool.ru`; browser permission and subscriptions are origin-specific.
7. Hide or close the recipient tab and send one message. Expect one generic localized Honey School notification containing no sender, student, lesson, or message text. Clicking it must focus or open the same-origin `/?chat=<conversationId>` deep link. With a visible client, expect no system notification; the unread badge must still update without reload.
8. Read the dialog before the push worker claims the delivery and confirm the row becomes `SKIPPED`. A successful push changes neither `delivered_at` nor read ticks and does not cancel the email digest. Repeated delivery for the same message/subscription must not create a second notification.

Read-only capability and sanitized monitoring checks:

```bash
curl -fsS -H "Authorization: Bearer $ACCESS_TOKEN" https://dev.online.honey.school/api/chat/push/capability | jq '{available, publicKeyPresent: (.publicKey | length > 0)}'
curl -fsS https://dev.online.honey.school/api/actuator/prometheus | grep -E '^playsay_chat_push_(deliveries|outcomes)'
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-data exec playsay-postgres-1 -c postgres -- \
  psql -d playsay -c "select status, count(*) from chat_push_delivery group by status order by status;"
```

Metrics are deliberately limited to delivery status/outcome. Do not add endpoint, subscription keys, user id, conversation id, message id, or content labels. Rising `invalid` outcomes mean browser endpoints returned permanent `404/410`; the worker deactivates those subscriptions and the user must opt in again. `retrying` indicates bounded provider/network retry, while `failed` means the configured retries were exhausted.

For push-first rollback, set `chatPush.enabled=false` in the affected environment values and deliver that GitOps commit before removing or rotating the environment Secret. Chat, receipts, unread reconciliation, and the email digest must continue normally while push is disabled. Do not delete delivery rows as part of rollback.

Read-only queue verification on the VPS:

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-data exec playsay-postgres-1 -c postgres -- \
  psql -d playsay -c "select recipient_user_id, status, attempts, due_at, sent_at, created_at from chat_email_digest order by created_at desc limit 20;"
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev logs deploy/api-gateway --since=20m | grep -E 'chat digest email failed'
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev logs deploy/email-service --since=20m | grep -E 'chat-unread-digest|delivery|provider'
```

## YouTube RF Relay

The product has a risk-flagged YouTube relay path for authorized Play&Say material video blocks. It is disabled by default and must stay disabled unless the business explicitly accepts the current risk profile.

Runtime controls in the `api-gateway` chart:

- `PLAYSAY_YOUTUBE_RF_RELAY_ENABLED`: must be `"true"` to allow relay decisions. Default is `"false"`.
- `PLAYSAY_YOUTUBE_RF_RELAY_GEO_COUNTRY_HEADER`: trusted reverse-proxy header used as IP geolocation country, for example `X-PlaySay-Geo-Country`.
- `PLAYSAY_YOUTUBE_RF_RELAY_REQUIRE_GEO_COUNTRY`: must stay `"true"` outside temporary dev testing. When `"false"`, the backend skips the trusted IP country header requirement but still requires an authenticated `countryCode=RU` app profile and all material/video policy checks.
- `PLAYSAY_MEDIA_SERVICE_BASE_URL`: internal ClusterIP URL, default `http://media-service.playsay-dev.svc.cluster.local`.
- `PLAYSAY_MEDIA_SERVICE_TOKEN`: shared secret used only for gateway -> media-service internal endpoints; created by `scripts/sync-media-secret.sh` as Kubernetes secret `playsay-media`.

Runtime controls in the `media-service` chart:

- `PLAYSAY_MEDIA_SERVICE_TOKEN`: same shared secret; required for `/internal/youtube/*`.
- `PLAYSAY_MEDIA_SERVICE_SESSION_TTL_SECONDS`: short-lived playback session TTL, default `900`.
- `PLAYSAY_MEDIA_SERVICE_MAX_UPSTREAM_RANGE_BYTES`: maximum upstream Range window for relay stream requests, default `1048576`.
- `PLAYSAY_MEDIA_SERVICE_MAX_THUMBNAIL_BYTES`: thumbnail download cap, default `5242880`.
- `PLAYSAY_MEDIA_SERVICE_YTDLP_PATH`: executable used by `media-service` for YouTube metadata, format selection, thumbnail source URL, and upstream media URLs; default `/usr/local/bin/yt-dlp`.
- `PLAYSAY_MEDIA_SERVICE_YTDLP_PLUGIN_DIRECTORY`: yt-dlp plugin search root; the pinned standalone binary requires `/usr/local/lib`, which contains `yt-dlp-plugins/yt_dlp_plugins`.
- `PLAYSAY_MEDIA_SERVICE_YTDLP_JS_RUNTIME`: JS challenge runtime; the pinned image uses `deno:/usr/local/bin/deno`.
- `PLAYSAY_YOUTUBE_POT_ENABLED`: dev-only switch for automatic YouTube PO Token support; default `false`.
- `PLAYSAY_YOUTUBE_POT_PROVIDER_BASE_URL`: loopback-only bgutil sidecar endpoint, default `http://127.0.0.1:4416`.
- `PLAYSAY_YOUTUBE_POT_ALLOWED_VIDEO_IDS`: comma-separated spike allowlist; keep empty outside the controlled dev experiment.
- `PLAYSAY_YOUTUBE_POT_PLAYER_CLIENTS`: yt-dlp player client list for allowlisted videos; spike default `mweb`.
- `PLAYSAY_YOUTUBE_POT_SLEEP_REQUESTS_SECONDS`: bounded delay between yt-dlp YouTube requests; spike default `1`.
- `PLAYSAY_MEDIA_SERVICE_FFMPEG_PATH`: pinned static ffmpeg used to merge separate MP4/M4A streams; default `/usr/local/bin/ffmpeg`.
- `PLAYSAY_YOUTUBE_CACHE_ENABLED`: independent cache feature flag, default `false`; it must have the same value in `api-gateway` and `media-service`.
- `PLAYSAY_MEDIA_SERVICE_CACHE_DOWNLOAD_TIMEOUT_SECONDS`: full download/merge timeout, default `600`.
- `PLAYSAY_MEDIA_SERVICE_CACHE_MAX_VIDEO_BYTES`: final MP4 cap, default `262144000` (250 MiB).
- `PLAYSAY_MEDIA_SERVICE_CACHE_TEMP_DIRECTORY`: disk-backed working directory, mounted as a size-limited `emptyDir`, default `/tmp/playsay-media-cache` with `1Gi` limit.

Relay eligibility is strict: the authenticated app profile must have `countryCode=RU`, the trusted IP country header must be `RU`, the user must already have normal Play&Say access to the material, the block must be a YouTube `videoEmbed`, and effective video metadata must show duration `<= 420` seconds and English language. If stored `videoMeta` is missing or incomplete, `api-gateway` may call the internal `media-service` metadata endpoint by parsed YouTube `videoId`; `media-service` uses `yt-dlp` without an external API key. Complete on-demand metadata is saved into the existing cache record. Missing metadata remains fail-closed only for RF relay and cache downloads. When RF relay is disabled, a valid YouTube ID returns the official privacy-enhanced embed even if duration or language is unavailable. Known policy violations, such as duration over seven minutes or a known non-English language, remain blocked.

When automatic metadata is unavailable, a teacher may enter the observed duration (`m:ss`, maximum `7:00`) and explicitly confirm English audio in the material editor. This stores `videoMeta.validationStatus=TEACHER_CONFIRMED`; changing the video URL or provider removes the confirmation. Existing material authorization remains the trust boundary for this write. No Google Cloud project or YouTube Data API key is required.

### Dev-only YouTube PO Token spike

The current pinned media image contains `yt-dlp 2026.07.04`, Deno `2.6.9`, bundled `yt_dlp_ejs`, and `bgutil-ytdlp-pot-provider 1.3.1`. The Helm chart can add the provider as a same-pod sidecar bound only to port `4416`; no Service or ingress exposes it. The media container calls it over `127.0.0.1`, and no account cookies or manually copied PO tokens are stored. The dev values enable the experiment only for the explicit test allowlist; every other video keeps the existing extractor path.

Verify the runtime before testing:

```bash
kubectl -n playsay-dev exec deploy/media-service -c media-service -- /usr/local/bin/yt-dlp -v --simulate 'https://www.youtube.com/watch?v=9r4D-D18f_g' 2>&1 \
  | grep -E 'yt-dlp version|Optional libraries|JS runtimes|Plugin directories|PO Token Providers'
kubectl -n playsay-dev get pod -l app.kubernetes.io/name=media-service \
  -o custom-columns=NAME:.metadata.name,READY:.status.containerStatuses[*].ready,RESTARTS:.status.containerStatuses[*].restartCount
```

Expected verbose signals for an allowlisted video are Deno under `JS runtimes`, the configured plugin directory, and a `bgutil:http` PO Token provider. Application logs may contain `potEnabled=true` and one of the bounded `failureKind` values (`EMBED_DISABLED`, `BOT_CHECK`, `PO_TOKEN_REQUIRED`, `RATE_LIMITED`, `FORMAT_UNAVAILABLE`, `PRIVATE_VIDEO`, `VIDEO_UNAVAILABLE`, `UNKNOWN`), but must not contain a token, visitor data, cookies, or extracted upstream URLs.

The spike matrix is `WX8HmogNyCY`, `8ChQVaEAKsk`, `BwHMMZQGFoM`, and `OsuWvoBWOnA`; `FkL8j0wIRf8` is diagnostic-only because YouTube may have removed it, and `9r4D-D18f_g` remains the non-kids control. Success requires metadata plus live relay and `MEDIUM` MinIO cache Range playback for at least three of the four matrix videos. Use temporary materials/references, archive them after evidence is captured, delete the test cache objects through the authenticated internal DELETE endpoint, and confirm two non-overlapping requests return `206` with correct `Content-Range`.

Dev acceptance on 2026-07-20 met the threshold: `WX8HmogNyCY`, `8ChQVaEAKsk`, and `OsuWvoBWOnA` passed English metadata, relay Range playback, and cached Range playback; `BwHMMZQGFoM` was transport-successful but correctly rejected by the product language policy because YouTube reports `id`. The teacher material UI also played `OsuWvoBWOnA` through the Play&Say video element even though normal owner embed is disabled (`paused=false`, `readyState=4`, timeline advanced, 720p). The first concurrent relay/cache attempt OOM-killed the main container at `896Mi`; dev therefore reserves `1280Mi` for the main container and caps JVM RAM percentages at `20/35`, leaving headroom for `yt-dlp` and `ffmpeg`. Treat a new OOM/restart during the same concurrency test as a regression.

Rollback is to set `youtubePot.enabled=false` in `values-dev.yaml` and sync ArgoCD; this removes the sidecar and makes all yt-dlp calls ignore the provider arguments. Do not delete unrelated cache objects, stop Docker/k3s/Amnezia, or change the public-site nginx configuration.

The `api-gateway` owns material authorization, policy decisions, `material_asset` rows, durable YouTube cache jobs, and material-to-cache references. The `media-service` owns `yt-dlp`, pinned static `ffmpeg`, in-memory playback sessions, quality selection, thumbnail/video bytes upload to MinIO/S3, and Range/chunked streaming. Gateway reserves/reuses a `VIDEO_THUMBNAIL` asset with provider `YOUTUBE` and metadata `{ blockId, videoId, sourceThumbnailUrl }`; if thumbnail storage fails, playback must continue and only a safe warning should be logged. Public video bytes do not pass back through gateway: playback responses return `relayUrl=/api/media/video-playback-sessions/{sessionId}/stream`, and the web-app nginx maps that path to `media-service`.

When the backend returns `BLOCKED` or `NEEDS_REVIEW` for an authorized material playback request, the web-app must show a local Play&Say unavailable state with the backend `mode/reason` instead of silently falling back to a YouTube iframe. This is intentional for RF relay testing: missing metadata, duration/language policy failures, or server decision errors must be visible without requiring the student's browser to resolve YouTube domains.

The RF relay frontend uses a custom Play&Say HTML5 player. `VIDEO_PLAYBACK_LOADING` is a neutral pending state, not an unavailable error. Before the learner presses Play, the relay `<video>` must keep `preload="none"` and must not attach the stream `src`; before that point there should be no `media-service stream response` log lines. The stream `src` must be attached imperatively from the user click handler, not rendered by React as a normal `src` prop, so the browser does not interrupt the first `play()` with a second load. After Play, the first click sets `src`, seeks to the clip start, calls `play`, retries a transient interrupted first `play()` while metadata is preparing, then normal browser Range requests may be large and may buffer client-side. The playback source is fixed when the short-lived session is created: an active relay session is never switched to a newly ready cache object.

The media stream service also bounds upstream range windows to reduce full-file upstream requests. Browser requests like `Range: bytes=0-` are forwarded upstream as a finite range capped by `PLAYSAY_MEDIA_SERVICE_MAX_UPSTREAM_RANGE_BYTES` (default `1048576` bytes), oversized explicit ranges are capped to the same window, and missing Range headers synthesize an initial bounded range. In `media-service stream response` logs compare `rangeHeader`, `upstreamRangeHeader`, and `rangeLimited=true|false`; a healthy first request should normally show `status=206`, `rangeLimited=true`, and a finite `contentRange`.

`api-gateway` logs playback decisions with material/block/session/video IDs, but must not log raw YouTube query values such as `si` or any extracted media URL. `media-service` logs metadata/session/stream/cache diagnostics with video ID, state, selected quality/height, byte size, attempt, and duration, but must not log upstream media URLs. The stream endpoint is `GET` permit-all because native HTML5 video requests cannot attach the SPA bearer token; the unguessable playback session id is the short-lived capability token, and unknown/expired sessions return `404`. Arbitrary upstream URLs remain forbidden. The only permitted video-byte cache is the controlled private object described below.

### YouTube MinIO cache

Saving a new or changed non-archived material reconciles every YouTube `videoEmbed` block in the same database transaction. References are unique by material/block and point to one shared `videoId + MEDIUM` cache row, so two materials never create two objects. Saving the material is not coupled to download success. Archiving removes its references. On startup, an idempotent reconciliation scans existing active materials once.

The single-thread gateway worker polls every 5 seconds and uses a 15-minute lease. Jobs move through `PENDING`, `IN_PROGRESS`, `READY`, `RETRY`, or `REJECTED`. An expired lease is claimable after a worker restart. Transient failures retry after 1, 5, and 30 minutes, then every 6 hours while at least one reference remains. The worker rejects metadata outside the existing English and `<=420s` policy before download. An oversized final file is also rejected; unavailable or transient download/storage failures never block material save or playback.

`media-service` implements idempotent `POST /internal/youtube/video-cache` and `DELETE /internal/youtube/video-cache/{videoId}?quality=MEDIUM` under the existing `X-PlaySay-Media-Service-Token`. It downloads the best compatible MP4 up to 720p without upscale; split video/audio streams are merged with the pinned static ffmpeg in the image. The final object is `youtube-cache/v1/{videoId}/medium.mp4`. Download uses the 1 GiB `emptyDir`, has a 10-minute timeout and 250 MiB final-file limit, then uploads from the file path so the JVM never retains the full movie.

For a new `MEDIUM` playback session, `media-service` validates the object with HEAD before selecting `MINIO_CACHE`; `LOW` and `HIGH` always use `YOUTUBE_RELAY`. The same short-lived public stream URL serves both sources. MinIO remains private, Range GET is bounded, and a missing/invalid cache automatically falls back to a freshly resolved relay stream. Playback responses expose `deliverySource=MINIO_CACHE|YOUTUBE_RELAY` and the gateway cache state. Objects with no references are retained for 30 days, then the daily cleanup calls media-service DELETE; a deletion error keeps the database row for the next attempt.

Monitor these Prometheus metrics: `playsay_youtube_cache_lookups_total`, `playsay_youtube_cache_streams_total`, `playsay_youtube_cache_downloads_total`, `playsay_youtube_cache_download_duration_seconds`, `playsay_youtube_cache_jobs_total`, `playsay_youtube_cache_job_duration_seconds`, and `playsay_youtube_cache_bytes`. Both backend images include the Prometheus Micrometer registry and expose `/actuator/prometheus`; the gateway security policy permits this scrape endpoint without a bearer token. `monitoring-lite` vmagent scrapes the cluster-internal `api-gateway` and `media-service` services every 30 seconds. Because active references have no TTL, alert on MinIO capacity and the total-ready-bytes gauge; the current dev MinIO PVC must not be treated as unlimited.

Safe rollout order:

1. Deploy the `api-gateway` migration/API with `video.youtube.cache.enabled="false"`; verify the new tables and gateway readiness.
2. Deploy the `media-service` image with yt-dlp, `/usr/local/bin/ffmpeg`, S3 access, and the 1 GiB temp volume, still with cache disabled.
3. Set `video.youtube.cache.enabled="true"` in the api-gateway dev values and `mediaService.youtubeCacheEnabled="true"` in media-service dev values, push `playsay-infra/develop`, and wait for both ArgoCD applications to become `Synced/Healthy`.
4. Save a policy-eligible YouTube block, confirm one cache row reaches `READY`, verify the MinIO key and a `MEDIUM` playback response with `deliverySource=MINIO_CACHE`, then request two ranges and expect `206` with correct `Content-Range`. Confirm `LOW`/`HIGH` return `YOUTUBE_RELAY`.
5. Check the corresponding Jenkins module builds and the final image tags recorded by ArgoCD before calling the rollout complete.

Fast cache rollback is non-destructive: set both cache flags to `"false"`, push `playsay-infra/develop`, and wait for the gateway and media-service rollouts. New sessions immediately use the existing tunnel; `READY` objects and rows remain available for a later re-enable. Do not delete MinIO objects during feature rollback. If the media-service image itself must be rolled back, disable the gateway flag first so no long internal download calls are started against the older service.

Useful RF relay log checks:

```bash
kubectl -n playsay-dev logs deploy/api-gateway --since=30m | grep 'YouTube RF relay playback decision'
kubectl -n playsay-dev logs deploy/api-gateway --since=30m | grep 'YouTube RF relay thumbnail'
kubectl -n playsay-dev logs deploy/media-service --since=30m | grep 'media-service yt-dlp'
kubectl -n playsay-dev logs deploy/media-service --since=30m | grep 'media-service stream response'
```

For a `YOUTUBE_METADATA_MISSING` report, expect fields like `urlKind=SHORT`, parsed `videoId=<id>`, and `videoMetaPresent=false` or `durationPresent=false` / `languagePresent=false`. A successful extractor lookup logs `media-service yt-dlp resolved metadata` and a gateway decision with `metadataSource=MEDIA_SERVICE_ON_DEMAND`. If extraction fails, the teacher may confirm metadata manually. With relay disabled, missing metadata produces `mode=EMBED`, `reason=RF_RELAY_DISABLED_METADATA_OPTIONAL`, and no playback session or media-service stream line.

Video relay streaming needs buffering disabled on both proxy layers. The web-app container nginx has a specific `/api/media/video-playback-sessions/` location before generic `/api/`, rewrites `/api/media/...` to `media-service`, and disables `proxy_buffering` / `proxy_request_buffering`. Host nginx must include the same specific `/api/media/video-playback-sessions/` location under `online.play-and-say.ru` with buffering off and long `proxy_read_timeout` / `proxy_send_timeout` values. After changing the host nginx generator on an existing VPS, re-render or manually verify `/etc/nginx/conf.d/playsay-k8s-dev.conf`, then run `nginx -t` and reload nginx without stopping Docker, k3s, or Amnezia.

The temporary dev RF relay spike is disabled after the 2026-08-18 YouTube bot-check incident: `video.youtube.rfRelay.enabled: "false"` and `video.youtube.rfRelay.requireGeoCountry: "true"`. Dev therefore uses the official embed; missing metadata does not block that mode. Re-enable relay only in a separate reviewed experiment after a new extractor path passes metadata, session, Range playback and cache acceptance without cookies or account credentials.

Do not trust a client-supplied geolocation header directly. Host nginx or another trusted edge proxy must strip any inbound `X-PlaySay-Geo-Country` header from the public request and set its own value before proxying to `web-app`/`api-gateway`. Outside the temporary dev test bypass above, keep `PLAYSAY_YOUTUBE_RF_RELAY_ENABLED=false` until that edge geolocation is configured and verified.

Fast rollback: set `helm-charts/api-gateway/values-dev.yaml` `video.youtube.rfRelay.enabled` back to `"false"`, commit to `playsay-infra`, push `develop`, and let ArgoCD roll out the disabled value. The relay stream endpoint accepts only short-lived playback session IDs; it must never be changed to accept arbitrary YouTube URLs. Logs must not include extracted upstream media URLs or secret values.

## Lightweight Monitoring

Dev monitoring uses a lightweight VictoriaMetrics GitOps app instead of full `kube-prometheus-stack`. The current dev is the AX41 guest `playsay-dev` (`10.60.0.30`, 2 vCPU/10 GiB); Jenkins runs separately on `playsay-ci` (`10.60.0.40`) and is not part of the dev workload baseline. The ArgoCD app is `monitoring-lite`, deployed to namespace `monitoring` from `helm-charts/monitoring-lite`.

Components:

- `victoria-metrics`: single-node time series storage, retention `3d`, PVC `5Gi`;
- `vmagent`: Prometheus-compatible scraper and remote writer to VictoriaMetrics;
- `kube-state-metrics`: pod/deployment/restart/readiness metadata;
- `blackbox-exporter`: HTTP probes for public Play&Say endpoints;
- `vmalert`: evaluates alert rules against VictoriaMetrics;
- `alertmanager`: routes alerts to Telegram if Telegram secret exists.

The Ansible-managed guest `prometheus-node-exporter` remains bound to `127.0.0.1:9100` on `playsay-dev`. Do not deploy a second node-exporter DaemonSet in the dev guest. `vmagent` runs with `hostNetwork: true` and scrapes the existing guest exporter through localhost. Its own HTTP listener is bound to `127.0.0.1` inside guest networking and is not exposed publicly.

LiveKit metrics are enabled in the `livekit` chart with `prometheus_port: 6789`; vmagent scrapes `livekit.livekit.svc.cluster.local:6789`.

Blackbox probes cover `online.play-and-say.ru`, `key.play-and-say.ru`, ArgoCD, VictoriaMetrics UI, and Jenkins login. The Jenkins probe must target `https://ops.play-and-say.ru:18443/jenkins/login`, not `/jenkins/`, because unauthenticated `/jenkins/` is expected to return `403 Forbidden` on a healthy controller.

Expected extra steady-state footprint is roughly `300-600Mi` RAM, depending on series count and scrape load. If memory pressure appears during Jenkins builds or group video tests, first reduce `monitoring-lite` retention/scrape targets before increasing VPS size.

Telegram alerts are optional at boot. Alertmanager starts with a null receiver when the secret is missing, so ArgoCD remains healthy. During the 2026-06-27 resource incident this meant active alerts were visible in Alertmanager/VMUI but were not delivered externally. To enable Telegram notifications, create the secret manually without printing values:

```bash
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
read -rsp "Telegram bot token: " TELEGRAM_BOT_TOKEN; echo
read -rp "Telegram chat id: " TELEGRAM_CHAT_ID
kubectl -n monitoring create secret generic playsay-telegram-alerts \
  --from-literal=bot-token="$TELEGRAM_BOT_TOKEN" \
  --from-literal=chat-id="$TELEGRAM_CHAT_ID" \
  --dry-run=client -o yaml | kubectl apply -f -
unset TELEGRAM_BOT_TOKEN TELEGRAM_CHAT_ID
kubectl -n monitoring rollout restart deployment/monitoring-lite-alertmanager
kubectl -n monitoring get secret playsay-telegram-alerts
kubectl -n monitoring rollout status deployment/monitoring-lite-alertmanager
```

Check monitoring state:

```bash
kubectl -n argocd get application monitoring-lite
kubectl -n monitoring get pods
kubectl -n monitoring top pods
```

Access VictoriaMetrics UI through the ops host:

```bash
curl -k -I https://ops.play-and-say.ru:18443/victoria-metrics/vmui/
```

Then open `https://ops.play-and-say.ru:18443/victoria-metrics/vmui/`.

The short `/vmui/` path redirects to `/victoria-metrics/vmui/`. The upstream is the localhost-only NodePort `127.0.0.1:32085`, backed by service `monitoring-lite-victoria-metrics`; direct public NodePort access must stay blocked by the k3s/host nginx coexist setup. Host nginx denies VictoriaMetrics admin/service endpoints under `/victoria-metrics/api/v1/admin`, `/debug`, `/flags`, and `/metrics`. Before staging/prod, protect VMUI with VPN/allowlist or shared ops auth.

Local port-forward remains useful if host nginx is being repaired:

```bash
kubectl -n monitoring port-forward svc/monitoring-lite-victoria-metrics 8428:8428
```

Then open `http://127.0.0.1:8428/victoria-metrics/vmui/`.

Useful smoke queries in VMUI:

```text
up
node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes
probe_success
kube_pod_container_status_restarts_total
```

### Cross-network classroom performance gate

The 2026-07-19 13:30–13:45 Europe/Moscow incident was not CPU or NIC saturation: host CPU stayed below 23% and traffic below 1 MiB/s, but available memory fell to `0.51–0.63 GiB`, swap and major page faults were active, and IO pressure reached about 7%. In the same two-party LiveKit room, RTT reached about `695 ms`, jitter `85 ms`, packet loss `4.6%`, NACK bursts hundreds per second, and logs contained multi-second clock-skew/DTLS reconnects. Treat browser main-thread pressure, collaboration WebSocket volume, host memory pressure, and the independent LiveKit media path as separate signals.

After changes to classroom realtime, LiveKit, TURN, or host capacity, repeat a 30-minute teacher/student run from different networks with camera/microphone, continuous drawing, and at least three shared HTML-game open/close cycles. Capture VictoriaMetrics and LiveKit metrics for that exact interval and accept the current 8 GiB node only when:

- drawing and game actions do not reset and do not cause visible media freezes longer than one second;
- there are no DTLS reconnects or multi-second media clock-skew entries;
- LiveKit RTT p95 is below `300 ms`, packet loss below `2%`, jitter p95 below `50 ms`, and NACK rate is not sustained above `50/s`;
- `node_memory_MemAvailable_bytes` remains at least `1 GiB`, with no sustained swap-in/out or major page faults;
- a 1000-point stroke produces incremental, linear Yjs traffic below `250 KiB`, and unchanged HTML-game DOM is not republished.

First fix application/TURN behavior and rerun this gate on the existing 8 GiB VPS. If memory or media criteria still fail while CPU and network throughput remain below saturation, upgrade the dev VPS to 16 GiB and repeat the same interval. Do not stop Docker, Amnezia, nginx, k3s, the public root site, or unrelated workloads during measurement or upgrade preparation.

## Post-Install Verification

Check the public site still works:

```bash
curl -I https://play-and-say.ru
```

Expected: `HTTP/1.1 200 OK`.

Check cluster health:

```bash
ssh root@89.124.113.223 "kubectl get nodes -o wide && kubectl get pods -A"
```

Expected:

- node status is `Ready`;
- ArgoCD pods are `Running`;
- Headlamp pod is `Running`;
- Jenkins pod is `2/2 Running`;
- Sealed Secrets pod is `Running`;
- kube-system pods are `Running`.

Check ops UI before DNS exists by forcing local resolution:

```bash
curl -k -I --resolve ops.play-and-say.ru:18443:89.124.113.223 https://ops.play-and-say.ru:18443/headlamp/
curl -k -I --resolve ops.play-and-say.ru:18443:89.124.113.223 https://ops.play-and-say.ru:18443/argocd/
curl -k -I --resolve ops.play-and-say.ru:18443:89.124.113.223 https://ops.play-and-say.ru:18443/jenkins/login
curl -k -I --resolve ops.play-and-say.ru:18443:89.124.113.223 https://ops.play-and-say.ru:18443/keycloak/
curl -k -I --resolve ops.play-and-say.ru:18443:89.124.113.223 https://ops.play-and-say.ru:18443/victoria-metrics/vmui/
curl -k -I --resolve online.play-and-say.ru:443:89.124.113.223 https://online.play-and-say.ru/
```

Expected:

- Headlamp: `200 OK`;
- ArgoCD: `200 OK`;
- Jenkins: `403 Forbidden` or login redirect, which means Jenkins is alive and requires authentication.
- Keycloak: `200 OK` or a redirect/login response, which means Keycloak is alive behind nginx.
- VictoriaMetrics VMUI: `200 OK`.
- Online SPA: `200 OK`.

Check existing services:

```bash
ssh root@89.124.113.223 "docker ps --format '{{.Names}} {{.Ports}}' && systemctl is-active nginx k3s docker && nginx -t"
```

Expected: Amnezia containers are present, nginx/k3s/docker are active, nginx syntax is successful.

Check public port hardening:

```bash
nc -vz -w 5 89.124.113.223 18443
nc -vz -w 5 89.124.113.223 6443
nc -vz -w 5 89.124.113.223 10250
nc -vz -w 5 89.124.113.223 9100
```

Expected: `18443` succeeds; `6443` and `10250` time out; `9100` is refused or timed out.

Known incomplete item after first bootstrap: ArgoCD root app stays `Unknown` until `https://github.com/mednov-ai/playsay-infra.git` exists, contains the pushed infra repository, and ArgoCD can read it.

## GitHub and Jenkins Credentials

Never paste GitHub tokens into chat, commits, shell history, or documentation. If a token is exposed, revoke it in GitHub immediately and create a new one.

Create these GitHub items before configuring Jenkins:

1. GitHub organization or account namespace: `mednov-ai`.
2. Repositories:
   - `playsay-platform`
   - `playsay-infra`
3. Push local folders to those repositories.
Create a GitHub token for Jenkins. The simplest MVP option is one fine-grained token with access to `playsay-platform` and `playsay-infra`:

- Repository contents: read/write
- Pull requests: read
- Metadata: read
- Webhooks: read/write if Jenkins should create webhooks automatically
- Packages: read/write for GHCR

In Jenkins, create credentials:

- `github-ghcr`: username/password credential. Username is your GitHub username or org bot user; password is the GitHub token with package write access.
- `github-infra-token`: username/password credential. Username is your GitHub username or org bot user; password is the GitHub token that can push commits and tags to `playsay-infra` and create tags in `playsay-platform`.

You may use one token for both credentials at MVP stage. Later, split them into narrower tokens.

Create credentials in Jenkins UI:

1. Open `https://ops.play-and-say.ru:18443/jenkins/`.
2. Go to `Manage Jenkins` -> `Credentials` -> `System` -> `Global credentials`.
3. Add `Username with password`.
4. For `ID`, enter `github-ghcr`; username is your GitHub username, password is the GitHub token.
5. Add the second `Username with password` credential with ID `github-infra-token`.

Do not store the token in `playsay-infra` or `playsay-platform`.

If you prefer CLI later, pass secrets only through a local untracked file such as `.env.local` or an interactive prompt.

## Shared External Activity Acceptance And Production Promotion

The web pipeline exports `VITE_EXTERNAL_ACTIVITY_ENABLED=true` for deployable dev builds and fixed-width numeric production releases. `scripts/ci/validate-ci-contracts.sh` verifies both branches of `Jenkinsfile.web-app`; a production release that omits the flag is not eligible for promotion. A deliberately disabled rollback build remains supported and must show the explicit unavailable state.

The required unpacked dev extension is version `0.1.8` or later. It allows `dev.online.honey.school`, `online.honey.school`, and `online.honeyschool.ru`, includes its package version in the version-1 `AWAITING_ACTION` acknowledgement, and temporarily uses the Chrome Debugger permission during an active activity. Version 0.1.8 adds per-event results, extension-side deduplication, and viewport refresh after resize or navigation. Older packages are not acceptance eligible; the web must show `EXTENSION_UPDATE_REQUIRED` before capture. Regenerate the ZIP and installation guide and confirm `0.1.8` on `chrome://extensions` before distribution. Every later shipped extension source, manifest behavior/permission, runtime bundle, or user-facing asset change requires another patch increment.

The current artifact is `0.1.11` (same permissions as 0.1.8). It sends key codes, so Backspace, Delete, Enter and arrow keys act on the provider page; check them in a text field. Version `0.1.10` removes the black bars that Chrome adds around a captured tab from pointer coordinates, so input lands correctly when the teacher window is not 16:9. Check clicks and drag near all four edges with a narrow and a wide teacher window. Version `0.1.9` added three behaviors:

- **Ordered dispatch.** Input is dispatched in order per session, with a bounded per-command guard.
- **Lighter input path.** Tab and viewport state is event-driven, and the input history is memory-only, so no storage write happens per event.
- **Readiness probe.** It answers the page `PING` probe.

The web accepts 0.1.8 and later. It forwards held-button drag movement only when the host acknowledges 0.1.9 or later, and it reports `EXTENSION_NOT_DETECTED` within about 2 s when the page bridge does not answer. Give every teacher the current artifact at rollout: regenerate the ZIP and installation guide, then confirm `0.1.11` on `chrome://extensions`. A live check with an older extension is not required. Teachers must reload open lesson pages after updating.

Before accepting a dev build, run the focused web/extension tests, localization integrity suite, production-mode build, and browser matrix on `https://dev.online.honey.school/` with one teacher and at least one student: student-first launch before teacher connection, outdated-extension rejection, successful acknowledgement/capture, real provider input from both roles, missing or disabled extension, closed provider tab, Retry with a new session, Return to lesson, and an immediate stop/relaunch. With 0.1.9, also cover:

- Wordwall and LiveWorksheets drag-and-drop from teacher and student;
- fast repeated clicks and typed text arriving in order;
- missing-extension detection within about 2 s;
- capture on a high-DPI or larger-than-1080p teacher display, checking video resolution, text legibility under throttled bandwidth, and teacher CPU with the camera publishing.

An authoritative teacher stop must clear an unowned student `REQUESTED` state even when its session id differs; an old host stop must not erase a replacement host session. A matching named video track from the trusted teacher must recover `ACTIVE` if a lifecycle packet is missed, and the student must show a localized connecting state until the track attaches. Participant pointer, keyboard and coalesced wheel input must use the dedicated `playsay-external-activity-v1` collaboration channel, independently of HTML-game realtime mode. If the socket is unavailable or its acknowledgement is uncertain, the same event id falls back through LiveKit and the host deduplicates it before extension dispatch. Verify the returned stable result and the input-only degraded UI without tearing down capture. The student must return to ordinary material without a black video surface and follow the replacement session.

The chart exposes this channel separately as `collaboration.externalActivityRealtime.enabled`; `required=true` fails rendering when it is disabled. Dev and production enable and require it, while `GAME_REALTIME_MODE` remains independently configurable and may stay `off`. Before delivery, render both environments and run:

```bash
./scripts/validate-external-activity-realtime.sh
```

During an authorized incident check, correlate only bounded counters and sanitized failures by timestamp, stage, transport, and stable result code. Useful metric families are `playsay_external_activity_active_connections`, `playsay_external_activity_buffered_amount_bytes`, `playsay_external_activity_input_total`, `playsay_external_activity_input_result_total`, `playsay_external_activity_input_latency_seconds`, and `playsay_external_activity_message_bytes`. Failure logs use the fixed event name `external_activity_input_failure`; do not query or export payloads. Successful input is aggregate-only. Never retain provider URL/content, pointer coordinates, key values, cookies, credentials, authorization data, tokens, or learner data.

After dev acceptance and separate production-release authorization, create the next fixed-width numeric platform branch and let the release dispatcher produce the matching reviewed infra candidate. Confirm `argocd-apps/prod/release-candidate.yaml` is `ready`, the web-app digest is immutable, the candidate source commit is the reviewed platform HEAD, and the production web build contract passed. Jenkins must not receive a production kubeconfig and must not sync the cluster.

After separate promotion authorization and the normal backup/migration gate, promote only that ready GitOps candidate. Canary extension 0.1.11 on both `https://online.honeyschool.ru/` and `https://online.honey.school/`: verify versioned acknowledgement, capture, a responsive Wordwall action from teacher and unlocked student input with returned results, one actionable negative path, Retry with a new session, Return to lesson, and immediate relaunch without a black participant surface. Stop promotion acceptance if either origin fails.

Collect only extension version, web build identity, timestamps, lifecycle/input stage, transport, and stable lifecycle/result codes. Never record provider page content, raw Chrome errors, target tab/stream ids, participant input values or coordinates, cookies, credentials, authorization data, tokens, or learner data.

Fast-lane rollback is GitOps-only: set `collaboration.externalActivityRealtime.enabled=false` and `required=false`, render/validate the chart, and promote the reviewed configuration. Existing clients then use the same-event-id LiveKit fallback; verify teacher and student input before declaring rollback complete. If the web itself must roll back, restore the previous immutable web image or produce an explicitly disabled web build through the reviewed GitOps path, then verify the normal classroom on the affected origin. Do not roll back backend/data, change extension permissions, use direct `kubectl apply`, or contact the deleted legacy contour. Extensions 0.1.8 and 0.1.9 remain compatible with the disabled or previous web release, because the 0.1.9 probe is additive. To roll back only the extension, reinstall the 0.1.8 artifact. The current web keeps working without the drag path. If the activity video's simulcast layer causes teacher CPU pressure, the corrective change disables `simulcast` in the web publish options through a normal web release. Do not hot-edit it.

## Vocabulary Practice Internal Callbacks

Personal vocabulary practice uses retryable service-to-service callbacks; there is no distributed transaction between assignments, vocabulary, and Key.

- `api-gateway` calls `vocabulary-service` through `PLAYSAY_VOCABULARY_SERVICE_BASE_URL`.
- `vocabulary-service` reports assignment progress through `PLAYSAY_API_GATEWAY_SERVICE_BASE_URL`.
- `keyboard-service` reports session-specific spelling results through `PLAYSAY_VOCABULARY_SERVICE_BASE_URL`.
- All internal endpoints require the existing `X-PlaySay-Service-Token`; never expose or print it.
- Dev chart values use namespace-qualified `*.playsay-dev.svc.cluster.local` addresses and prod values use `*.playsay-prod.svc.cluster.local`. Do not route these callbacks through public nginx.
- Assignment preparation, assignment progress, and Key results are durable outbox operations. A temporary peer outage should leave retryable rows and must not create duplicate sessions or attempts after recovery.

The dev web build enables `VITE_VOCABULARY_PRACTICE_ENABLED`, `VITE_VOCABULARY_HOMEWORK_ENABLED`, `VITE_VOCABULARY_LIVE_ENABLED`, `VITE_VOCABULARY_KEY_ENABLED`, and the composer/rail cutover flag `VITE_PERSONAL_PRACTICE_V2_ENABLED`. The web pipeline also sets `VITE_KEYBOARD_ORIGIN=https://dev.key.honey.school` for dev and `VITE_KEYBOARD_ORIGIN=https://key.honey.school` for production; do not replace these with a source-code hardcode. For release 01.008.00 the production web build includes V2 and the accepted DEV product flags. Synchronize and verify the compatible vocabulary, keyboard and gateway schemas and services before the Key and school web images. UI rollback changes only the cutover/build flags or restores the previous web image; do not roll back or delete the compatible Liquibase tables.

Adaptive vocabulary uses backend controls `PLAYSAY_VOCABULARY_COMPOSER_ENABLED`, `PLAYSAY_VOCABULARY_ADAPTIVE_POLICY_ENABLED`, `PLAYSAY_VOCABULARY_DELIVERY_POLICIES_ENABLED`, `PLAYSAY_VOCABULARY_KEY_NGRAMS_ENABLED`, `PLAYSAY_VOCABULARY_GENERATED_MEDIA_ENABLED`, and `PLAYSAY_VOCABULARY_LEXICAL_BACKFILL_ENABLED`, with matching dev web build flags and `VITE_VOCABULARY_TYPED_TARGETS_ENABLED` in Honey School Key. AX41 dev and the 01.008.00 production overlay enable all six vocabulary controls. The Key production build also enables typed targets. Rollback disables new launches and generation first, while additive tables, accepted evidence, approved assets, and immutable active snapshots remain readable.

Generated vocabulary images use the vocabulary-service-owned `vocabulary-media/` prefix and the dedicated `playsay-vocabulary-media` bucket. Dev uses MinIO at `http://minio.storage.svc.cluster.local:9000`, credentials from `playsay-object-storage`, and may create the missing dedicated bucket. The image generator uses `playsay-openai/api-key` through `PLAYSAY_VOCABULARY_MEDIA_API_KEY`; never copy either secret value into Helm, logs, evidence, or chat. The 01.008.00 production MinIO chart provisions the private bucket with a bounded Job. Verify the Job and private access before synchronizing vocabulary-service. Its S3 client keeps automatic bucket creation disabled. The Job leaves existing objects and retention settings untouched. Keep approved and superseded objects referenced by practice history. Teachers or administrators review candidates before reuse. The application caps regenerations at five per actor and lexical sense per hour. First-use generation deduplicates concurrent requests per sense and policy. These controls do not set a provider-wide spending cap.

Operator-safe endpoints `GET /internal/vocabulary/diagnostics` and `POST /internal/vocabulary/reconcile` report or retry stale projections, assignment callbacks, stuck generation, and bounded missing-object checks. The corresponding Key endpoints are `GET /internal/keyboard/vocabulary/diagnostics` and `POST /internal/keyboard/vocabulary/reconcile`. They require `X-PlaySay-Service-Token`, fail closed when it is absent, and must be inspected only through counts, ages, and sanitized error codes—never answer, example, prompt, subject, object-key, or callback payload columns.

Roll out Personal Practice V2 in this order:

1. Deploy `vocabulary-service` migrations/backend and compatible `api-gateway`; verify practice-plan tables and internal callback health.
2. Deploy `web-app` with `VITE_PERSONAL_PRACTICE_V2_ENABLED=true` in dev, then `keyboard-app`/`keyboard-service`.
3. Verify preview `planId + revision` publication, one live run per lesson, presence-aware recipients, reconnect recovery, homework progress, and the exact Key session set.
4. If the UI must be rolled back, disable the V2 build flag or restore the previous web image. Keep plan/item-v2 columns in place so in-flight sessions remain readable.
5. For adaptive acceptance, verify one real first-use generation, teacher/admin candidate review, approval, learner delivery, regeneration without replacing the approved revision, and text-only behavior during generator or object-store failure.

After rollout, verify without printing payloads:

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev get deploy \
  api-gateway vocabulary-service keyboard-service web-app
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev rollout status deploy/vocabulary-service --timeout=5m
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev rollout status deploy/keyboard-service --timeout=5m
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev rollout status deploy/api-gateway --timeout=5m
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n playsay-dev rollout status deploy/web-app --timeout=5m
```

If callbacks accumulate, inspect only row counts, retry timestamps, and sanitized error classes. Do not select vocabulary snapshot, answer, or outbox payload columns into terminal output.

## JVM Dependency Security

The platform policy is owned by `playsay-platform/docs/dependency-security.md`. Every checked-in JVM module pipeline, including Keycloak and the manual full-backend path, runs the OWASP gate before testing, migrations or image publication. Deployment and remote CI execution still require separate authorization.

Local commands, from `playsay-platform` (Java 21 and Gradle 8.14.4 are locally verified for inventory):

```bash
./scripts/ci/check-jvm-dependencies.sh inventory
./scripts/ci/check-jvm-dependencies.sh all
./scripts/ci/check-jvm-dependencies.sh api-gateway
./scripts/ci/check-jvm-dependencies.sh keycloak-standalone
```

Use `GRADLE_BIN` to select an installed Gradle executable matching CI. `inventory` resolves dependencies and reports coverage only; it is not vulnerability clearance. Full verification includes all discovered JVM modules plus the separate build-logic build. Module verification includes its project dependency closure plus build-logic. Shared scanner/build changes fan out to all JVM publication targets, including Keycloak.

For API access, request an NVD key at <https://nvd.nist.gov/developers/request-an-api-key>. Locally provide `NVD_API_KEY` through the environment or store only the raw value in `playsay-platform/.env.nvd-api-key` with mode `0600`; `.env.*` is ignored by Git. `NVD_API_KEY_FILE` can select another private file. The runner reads it as data, never executes it. Do not paste keys into chat, command arguments, commits or logs. Without a key, the runner uses official NVD JSON 2.0 feeds and requires modified-feed metadata no older than 48 hours; stale or unavailable data fails closed.

Jenkins credentials are owned by JCasC: on every controller start it replaces the system credential store with the entries in `jenkins/jcasc/playsay-credentials.yaml`, so a credential added only in the Jenkins UI disappears at the next restart. On 2026-12-04 the AX41 host was powered off for a disk replacement; the restarted controller dropped the UI-added `nvd-api-key` and every JVM build then failed at the security stage. Provision `nvd-api-key` only as field `nvd-api-key` of the Kubernetes Secret `jenkins/playsay-jenkins-credentials`, without printing it (pipe the value through stdin into `kubectl patch --patch-file /dev/stdin`), and keep it declared in the JCasC file, `controller.additionalExistingSecrets` of `jenkins/values-ci.yaml` and the required-key check of `scripts/bootstrap-jenkins-ci.sh`. Store the Secret field before rolling out a JCasC file that references it. JVM Jenkinsfiles bind it as `NVD_API_KEY`. The single CI Jenkins builds both DEV and release candidates, so this one credential also covers production release builds. A missing credential stops the stage; do not weaken the gate to bypass provisioning. Configure any cache seed through `DEPENDENCY_SECURITY_CACHE_SEED`: use a completed database directory from the same scanner version/schema, supplied read-only, copied to a unique writable directory under `backend/build/dependency-security-data/` for each run. Never share a live H2 database between parallel jobs. A seed still requires successful advisory refresh. First bootstrap may take minutes; the pipeline bounds the security stage to 45 minutes, the JVM job to 75 minutes, and its agent pod to 90 minutes so initial advisory bootstrap has time to finish.

Reports are retained at `backend/build/reports/dependency-security/<run-id>/`, including status, source revision/timestamps, advisory provenance/update time, module/configuration inventories and per-project HTML/JSON findings. Jenkins archives them in `post/always`, including failed runs. A nonzero exit or missing final state means failure/incomplete analysis; `inventory-only` is not a passing security gate. Keep before/after evidence when remediating dependencies. Database directories contain only scanner data and are not archived as build reports.

The full-backend Jenkins job uses a 1.5 GiB Gradle heap and a 3 GiB Gradle
container for the complete multi-module inventory, without changing scanner
coverage or policy. On 2026-11-03, full job 2 exhausted the default Java heap
during backend inventory; its reports remain failed/incomplete evidence.
Review available CI memory, then repeat the exact-source full gate with the
bounded heap and retain the fresh results before publication.

DEV web build 407 was OOMKilled during the newer document-viewer bundle at a
3 GiB container limit. Build 408 with a 4 GiB container exhausted its 2 GiB
V8 heap. The revised Node container reserves 3 GiB, has a 3 GiB heap and a
5 GiB limit, leaving room for native allocations. Review CI node capacity and
repeat the native exact-source build; neither failure is successful evidence.

The AX41 CI rollout uses a closed OWASP 13.0.0 database snapshot at `dependency-security-seed` inside each existing JVM `jenkins-agent-cache` Gradle subdirectory (including `gradle-full` and `gradle-keycloak-lesson-authenticator`). Provision the identical checksum-verified snapshot with read-only file permissions. JCasC file `jenkins/jcasc/playsay-environment.yaml` owns the only global agent environment entry, `DEPENDENCY_SECURITY_CACHE_SEED=/home/gradle/.gradle/dependency-security-seed`, and the bootstrap/upgrade passes it with the other JCasC scripts. Do not set global environment through the Script Console: the chart deletes `config.xml` on every controller pod start, so such entries are lost. On 2026-12-10 the earlier Script Console entry was found missing after controller restarts, and builds had silently fallen back to cold bootstrap. `scripts/configure-jenkins-dependency-security-cache.groovy` is superseded and must not be used. Never seed from an active database, include credentials, or replace a snapshot while a job copies it. Each invocation copies the snapshot into its private workspace and must refresh advisories successfully. Dependency-Check KEV analysis remains enabled; the platform runner defaults to CISA's official `cisagov/kev-data` GitHub mirror because the canonical `www.cisa.gov` JSON endpoint may return 403 from CI egress networks. Override `DEPENDENCY_SECURITY_KEV_URL` only to an approved CISA mirror and record the override in release evidence. Periodically replace the seed between builds using a completed current-schema run; a missing, incompatible or unrefreshable seed fails the gate. To return to cold bootstrap, remove only this entry from the JCasC file and roll out the controller configuration.

On 2026-11-03 the closed advisory snapshot from successful Keycloak security
stage 23 was installed in all eleven CI seed directories after checking the
source and target handles. Its `odc.mv.db` SHA-256 is
`420c0db45fbf543ba4c58b41e80856c6092e894a5217de64b6e9d4ba109844dc`;
previous snapshots remain recoverable. Every build still refreshes advisories
and independently evaluates its exact source; this cache is not clearance.

The local remediation record and outstanding toolchain/Keycloak blockers are in `playsay-platform/docs/security/dependency-remediation-2026-09-08.md`. The owner-approved temporary exception in `playsay-platform/backend/gradle/dependency-security-accepted-risks.json` permits only the recorded CVE/package-version/build/module combinations for CVE-2026-53914 and CVE-2026-62380 until 2026-10-08 00:00 UTC. Keep these findings visible and retain `gate.json`; `passed-with-accepted-risks` is release eligibility under acceptance, not a clean scan. New/unlisted findings and expired exceptions still block. Do not automatically renew or broaden acceptance. Check official upstream fixes during release preparation; remove the corresponding exception after a compatible upgrade is verified.

On 2026-10-14 the owner conditionally renewed the exact CVE-2026-53914 Kotlin tooling matrix for one calendar month after checking official upstream fixes: expiry **2026-11-14 00:00 UTC (03:00 MSK)**. Latest Detekt alpha.6 still embeds Kotlin 2.4.10; application Kotlin is already 2.4.20. The other CVE-2026-62380 / Keycloak Netty acceptance remains expired. See platform `docs/security/jvm-risk-renewal-2026-10-14.md`. Two existing wrong-product suppressions (dependency-management-plugin 1.1.7 / Spring Framework and loader-tools 4.0.8 / Spring Tools IDE) were independently revalidated against official JARs/advisories through the same deadline, with unchanged artifact/advisory sets. Other suppression expiry dates are unchanged. After integrating policy, require a fresh successful advisory update and both archived gate files; prior failed reports or a local policy replay are not clearance. Preserve `passed-with-accepted-risks` labeling and stop publication on unmatched findings. Renewal does not authorize production promotion.

On advisory/network failure, inspect the sanitized failure class and credential availability, then rerun with a healthy data source. On incompatible/corrupt cache errors, choose a fresh invocation without the seed. Do not purge a database another run might be using. Do not use debug logging with credentials. High/Critical findings outside an active exact owner-approved exception stop publication; remediate compatible direct/BOM/transitive versions and rerun affected tests/contracts/packages and the full scan. Validate Keycloak findings against its pinned runtime image, not solely compileOnly dependencies. No direct runtime changes are part of this procedure.

A successful security stage must archive nonempty reports before image publication; verify the archived `status.txt` and both `gate.json` files through Jenkins. Report permissions permit the separate Jenkins agent UID to read them, while database directories remain private. The final post action also retains available failure reports.

For authorized activation, verify the Jenkins credential binding, the full and selected-module reports, an intentional isolated failing fixture stopping publication, report retention on failure, and normal affected-target/branch-head guards. Record the CI revision and evidence; local CI contract tests do not prove an actual Jenkins run.


### Vocabulary returned-work migration

Vocabulary migration `2026-09-19-001-vocabulary-rework-archive.xml` adds recipe archival and immutable child sessions for returned homework. It runs through the vocabulary Jenkins migration stage with runtime Liquibase disabled. Verify the vocabulary image and successful migration before accepting gateway RETURN behavior. If gateway reaches the new version first, a failed return leaves its review unchanged and may be retried after vocabulary is ready.

After a rework child has been created, an image that assumes one session per practice/owner is not a compatible rollback. Preserve the new schema and history and deploy a forward fix; do not drop child sessions, restore the old uniqueness constraint, or manually rewrite assignment pointers. For acceptance, use two synthetic learners (one with a wrong answer, one all correct), return both, verify 1 versus full frozen item count, finish and accept, then confirm old-session callbacks cannot overwrite current progress. Recipe deletion must return 204 on repeat and leave historical plans readable.

### Dev vocabulary memory headroom

DEV vocabulary retains a 256 MiB JVM heap and uses a 768 MiB container limit. The extra container headroom covers JVM native memory and image/Key processing; the previous 512 MiB limit produced an observed OOMKilled exit during authenticated vocabulary acceptance. Resource changes go through `helm-charts/vocabulary-service/values-dev.yaml` and ArgoCD. Monitor container restarts and working-set memory during acceptance; a successful restart alone does not close the failed user flow.

## Jenkins Branch Builds and Build Labels

Jenkins platform jobs are configured by:

```bash
./scripts/configure-jenkins-jobs.sh
```

The bootstrap/add-ons script runs it automatically after Jenkins is installed. The configured jobs are:

- `playsay-platform-dispatch-webhook`: the only Generic Webhook Trigger receiver; validates `develop` or numeric release payloads and asynchronously invokes exactly one internal dispatcher;
- `playsay-platform-dispatch-develop`: internal develop dispatcher; a newer develop push aborts the older dispatcher;
- `playsay-platform-dispatch-release`: internal numeric release dispatcher; release candidates are serialized independently of develop;
- `playsay-platform-develop`: manual full dev rebuild compatibility job; it rejects release branches and the dispatcher does not call it;
- `playsay-api-gateway-develop`: tests/packages `api-gateway`, checks OpenAPI, builds/pushes the image, then routes its reference to dev or the matching production release;
- `playsay-ai-tutor-service-develop`: tests/packages `ai-tutor-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-vocabulary-service-develop`: tests/packages `vocabulary-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-game-adapter-service-develop`: tests/builds the public `@playsay/game-sync` package and stateless `game-adapter-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-web-app-develop`: generates the API client, lints/tests/builds `web-app`, tests/packages `browser-extension` and archives `frontend/browser-extension/playsay-browser-extension.zip`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-collaboration-service-develop`: tests/builds `collaboration-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-media-service-develop`: tests/packages `media-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-payment-service-develop`: tests/packages `payment-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-registration-service-develop`: tests/packages `registration-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-email-service-develop`: tests/packages `email-service`, builds/pushes its image, then routes its reference to dev or the matching production release;
- `playsay-keycloak-develop`: tests/packages the lesson Authenticator SPI, builds the pinned optimized custom Keycloak image, records its immutable digest, then routes its reference to dev or the matching production release;
- `playsay-keyboard-backend-develop`: downstream keyboard backend job;
- `playsay-keyboard-frontend-develop`: downstream keyboard frontend job.

The DEV Keycloak rollout check matches the container named `keycloak` in the StatefulSet and every replica against the requested digest. A TLS proxy may appear first and uses its own image. Require a fully observed rollout, the expected container names and ready containers with zero restarts in every replica.

Both dispatchers have `BRANCH_NAME`, `GITHUB_BEFORE`, `GITHUB_AFTER`, optional `FORCE_TARGETS=all|target1,target2`, and `MAX_PARALLEL_MODULE_JOBS`. DEV and release accept requests from 1 to 4 and cap each dispatcher at two concurrent module jobs. The gateway runs alone, followed by batches of up to two other modules. The web job runs last. The shared Kubernetes cloud cap remains four agent pods across all jobs. The analysis agent is released before downstream work. Module jobs are manual/dispatcher-only and do not have GitHub webhook triggers. All module jobs checkout `GITHUB_AFTER` when it is provided, so they build the same source commit the dispatcher analyzed. Immediately before a deployable GitOps update, every module job runs `scripts/ci/assert-current-branch-head.sh`; if a newer push moved the branch, the stale build exits without changing infra. `playsay-platform-develop` stays available as a manual dev-only full rebuild safety valve with `AFFECTED_TARGETS=all`, but it is no longer part of automatic dispatch and rejects `release/*`.

Parallel module jobs may update different chart files on `playsay-infra/develop` at the same time. A rejected non-fast-forward GitOps push is expected in that race: `scripts/ci/update-environment-image.sh` must return to its stable workspace, remove the stale temporary clone, clone the latest infra branch again, reapply only the owned chart update, and retry up to five times. Do not interpret the first rejected push as a missing `develop` branch, and do not serialize the dispatcher merely to avoid this recoverable Git race.

Module jobs have a `BRANCH_NAME` parameter and module-specific build label prefixes:

- `api-gateway`: `api-dev-N` on `develop`;
- `web-app`: `web-dev-N`;
- `collaboration-service`: `collab-dev-N`;
- `game-adapter-service`: `game-adapter-dev-N`;
- `media-service`: `media-dev-N`;
- `payment-service`: `payment-dev-N`;
- `registration-service`: `registration-dev-N`;
- `email-service`: `email-dev-N`;
- `keyboard-service`: `key-backend-dev-N`;
- `keyboard-app`: `key-frontend-dev-N`.

Non-`develop` labels prefix the branch with the module name, for example `web-feature-task-1-N` or `api-rel-1.001.00-N`, sanitized for Docker/Git/Kubernetes label safety.

Deployable dev branches are `develop`, `codex/*`, `feature/*`, and `hotfix/*`. Strict numeric `release/<number>.<number>.<number>` branches publish images and matching `values-prod.yaml` digests only; they never update dev, run dev migrations, or use the dev kubeconfig for rollout. Other branches run build/test stages but skip image publishing, source tagging, and GitOps updates.

The shared Generic Webhook Trigger token belongs only to `playsay-platform-dispatch-webhook`. Its single filter accepts `refs/heads/develop` or numeric `refs/heads/release/<number>.<number>.<number>`, extracts `ref` into `BRANCH_NAME`, reads GitHub `before`/`after`, rejects `refs/tags/*`, and ignores branch deletion events where `after` is forty zeroes. The router asynchronously forwards all parameters to exactly one internal job; the internal develop/release dispatchers have no webhook triggers. This avoids one delivery being interpreted against two jobs or two parameter defaults. The selected dispatcher runs `scripts/ci/detect-affected-targets.mjs`, executes requested validation suites, starts only the needed downstream jobs in bounded batches of up to four, waits for all results, and fails if any validation or downstream job fails. A supersede interruption must escape the downstream build step immediately; it is never converted into a normal module failure and must not start another batch.

Affected-target policy:

- `frontend/keyboard-app/**` -> `playsay-keyboard-frontend-develop`;
- `backend/keyboard-service/**` -> `playsay-keyboard-backend-develop`;
- `frontend/web-app/**` -> `playsay-web-app-develop`;
- `frontend/game-adapter-service/**` -> `playsay-game-adapter-service-develop`;
- `frontend/game-sync-sdk/**` -> `playsay-game-adapter-service-develop` and `playsay-web-app-develop`;
- `frontend/browser-extension/**` -> `playsay-web-app-develop`;
- `backend/api-gateway/**` -> `playsay-api-gateway-develop`;
- `contracts/openapi.yaml` -> `playsay-api-gateway-develop` and `playsay-web-app-develop`;
- `backend/ai-tutor-service/**` -> `playsay-ai-tutor-service-develop`;
- `contracts/ai-tutor-openapi.yaml` -> `playsay-ai-tutor-service-develop` and `playsay-web-app-develop`;
- `backend/vocabulary-service/**` -> `playsay-vocabulary-service-develop`;
- `contracts/vocabulary-openapi.yaml` -> `playsay-vocabulary-service-develop`, `playsay-web-app-develop`, and `playsay-keyboard-frontend-develop`;
- `contracts/registration-openapi.yaml` -> `playsay-registration-service-develop` and `playsay-web-app-develop`;
- `backend/media-service/**` -> `playsay-media-service-develop`;
- `backend/payment-service/**` -> `playsay-payment-service-develop`;
- `backend/registration-service/**` -> `playsay-registration-service-develop`;
- `backend/email-service/**` -> `playsay-email-service-develop`;
- `backend/keycloak-lesson-authenticator/**` -> `playsay-keycloak-develop`;
- `collaboration-service/**` -> `playsay-collaboration-service-develop`;
- shared backend config/code -> all backend targets including `keyboard-service`;
- shared frontend config/lockfile -> `web-app`, `game-adapter-service`, and `keyboard-app`;
- the matching module `Jenkinsfile.*` -> only that module;
- dispatcher/common CI files -> `ci-contracts` validation without product image builds;
- smoke scripts -> `smoke-syntax` validation without product image builds;
- unknown source paths or invalid/unavailable Git ranges -> fail before downstream work and require an explicit routing rule or operator `FORCE_TARGETS`;
- docs-only Markdown/docs/spec changes -> no downstream jobs.

For the first push of a numeric release, GitHub sends a zero `before`. The detector resolves `argocd-apps/prod/current-release.txt` from infra `develop`, fetches the matching platform release branch, and compares its tree with the new release HEAD without requiring the two histories to be ancestors. If that production baseline cannot be resolved, the release stops unless an operator intentionally supplies `FORCE_TARGETS`.

Before release module jobs, Jenkins creates or resumes the matching infra release branch and writes `argocd-apps/prod/release-candidate.yaml` with `status: building`. A new branch starts from current infra `develop`, overlays running production `image`/`build` metadata from `current-release.txt`, and rewrites all prod ArgoCD `targetRevision` values to the new branch. Retries retain all previously affected targets. After every affected module succeeds, the finalizer verifies the platform branch HEAD, affected `build.commit` and immutable digests, unchanged image/build metadata for unaffected charts, every prod target revision, and `helm template` output before changing the manifest to `status: ready`. Jenkins never receives a prod kubeconfig, never changes `current-release.txt`, and never syncs production; promotion remains a separate reviewed operator action with the migration gate.

Trigger `codex/*`, `feature/*`, and `hotfix/*` branches manually through the required module jobs with explicit `BRANCH_NAME`, `GITHUB_BEFORE`, and `GITHUB_AFTER`; neither webhook dispatcher accepts topic branches. `MAX_PARALLEL_MODULE_JOBS` may be set from `1` through `4`; use `1` to serialize a DEV run during recovery. For direct module starts, complete the gateway before starting other JVM builds. The global four-agent Kubernetes cloud cap still applies.

The build label is written to:

- Jenkins build display name;
- GHCR image tags for affected images: `playsay-api-gateway`, `playsay-web-app`, `playsay-collaboration-service`, `playsay-media-service`, `playsay-payment-service`, `playsay-registration-service`, `playsay-email-service`, `playsay-keyboard-service`, and `playsay-keyboard-app`;
- Git tags in `playsay-platform` and `playsay-infra`;
- Helm `values-dev.yaml` build metadata;
- Kubernetes pod labels and annotations under `playsay.io/*`.

Build labels are immutable commit identities. Before enabling a migrated/restored module job, find the historical maximum for its prefix (for example `web-dev-*`) in both `playsay-platform` Git tags and GHCR, then set that Jenkins job's `nextBuildNumber` strictly above the maximum. Do not retry a collision with the same number. `scripts/ci/tag-source-commit.sh` now resolves an existing annotated/lightweight tag and succeeds only when it points to the requested `GIT_COMMIT`; a different commit fails the build with `Source tag collision`.

Every Kaniko module build must leave a valid `image-digest.txt`. Both dev and numeric release GitOps updates validate `sha256:<64 hex>` and write `.image.digest` together with `.image.tag` and `.build.*`; the rendered Deployment must therefore use `repository@sha256`, while the tag is traceability metadata. After rollout, verify the values commit, ArgoCD revision, pod image ID and source commit agree:

```bash
git -C playsay-infra show origin/develop:helm-charts/web-app/values-dev.yaml | yq '.image, .build'
kubectl -n playsay-dev get deploy web-app -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
kubectl -n playsay-dev get pod -l app.kubernetes.io/name=web-app -o jsonpath='{.items[0].status.containerStatuses[0].imageID}{"\n"}'
```

Check what is deployed:

```bash
kubectl -n playsay-dev get pods --show-labels
kubectl -n playsay-dev get pod -l app.kubernetes.io/name=api-gateway -o jsonpath='{.items[0].metadata.annotations}'
```

Backend service image builds are intentionally runtime-only. Each backend module job runs only its own `:service:test` and `:service:bootJar`, then Kaniko builds the matching runtime Dockerfile by copying the already-built jar from that module's `build/libs`. Because these Kaniko builds use `backend/` as the Docker context, `backend/.dockerignore` must re-include every backend image's `build/libs/*.jar` path; otherwise an image can build and push without `/app/app.jar`. Only `playsay-media-service` adds the standalone `yt-dlp_linux` release asset to `/usr/local/bin/yt-dlp` and copies `/ffmpeg` from the pinned `mwader/static-ffmpeg:7.1.1` image into `/usr/local/bin/ffmpeg`; do not reintroduce general package provisioning, Python installation or an in-image Gradle build. For the reviewed stack-upgrade security remediation only, the nine application JVM Dockerfiles update the already-installed `libpcre2-8-0` from signed Ubuntu repositories, require version `10.46-1ubuntu0.1` or newer, and remove package indexes before copying the externally built jar. The gateway and vocabulary Dockerfiles also update the already-installed `apt` and `libapt-pkg7.0` to at least `3.2.1ubuntu0.1`. The reviewed gateway remediation for CVE-2026-82560 additionally updates the already-installed `perl-base` to at least `5.40.1-7ubuntu0.4`; see platform `docs/security/2026-11-12-gateway-perl-base.md`. These explicitly named package updates are scoped exceptions to the earlier blanket `apt-get update` restriction; they do not permit extra application toolchains or host package operations. The base is pinned to the reviewed Temurin25.0.5+8 multiarch index, and every resulting exact image must pass the full fresh scan before publication.

Frontend image builds are intentionally runtime-only too. `playsay-web-app-develop` runs `npm --workspace web-app run generate/lint/test/build`, then Kaniko builds `frontend/web-app/Dockerfile` by copying the already-built `web-app/dist` into nginx. `playsay-keyboard-frontend-develop` does the same for `keyboard-app`. Do not add `npm install`, `npm ci`, or `npm run build` back into frontend Dockerfiles unless the pipeline is redesigned.

The `playsay-web-app-develop` Node container sets `NODE_OPTIONS=--max-old-space-size=1024` inside its `1536Mi` memory limit and requests `768Mi`. The Vite production bundle uses about `878Mi` Node heap plus `esbuild`/native overhead, so `1Gi` cgroup memory is insufficient. Keep this individual Node build capped at one CPU; global module parallelism is separately bounded to four agents on dedicated CI.

The DEV gateway Gradle container requests `450m/1536Mi` and is limited to one CPU and `3Gi`. It uses `ActiveProcessorCount=1`, one Gradle worker and one `512m` test fork. The daemon uses `-Xmx768m -XX:MaxMetaspaceSize=768m` and Kotlin compiles in-process. The task cache stays in the job-specific `gradle-api-gateway` subPath. Tests under `-PlowMemoryTests` run on every build. On 2026-12-03 a DEV batch with the former two-fork, 4Gi gateway and three other JVM modules left 107100 KiB available in the 8 GiB CI guest. Guest memory pressure exceeded 98% and Jenkins and SSH stopped responding. After the batch was aborted, both recovered with over 5 GiB available. Watch `MemAvailable`, memory pressure, swap growth and Jenkins responsiveness during the first full delivery under the smaller limits.

The `playsay-ai-tutor-service-develop` Gradle container follows the same bounded pattern: request `384Mi`, limit `1536Mi`, daemon `-Xmx384m / MaxMetaspaceSize=192m`, one `384m` test fork, `--max-workers=1`, and `-Pkotlin.compiler.execution.strategy=in-process`. Build `ai-tutor-dev-8` was aborted on 2026-07-13 after the former `3Gi`/`-D` configuration drove host load to about `15`, available memory below `500Mi`, and swap above `1.7Gi`. Keep each AI Tutor build single-worker and do not restore the unbounded compiler daemon; it may run beside other bounded module jobs only on dedicated CI.

Jenkins Kubernetes cloud permits at most four agent pods, enables orphan pod garbage collection with a 300-second timeout, and limits each injected `jnlp` container to `50m/128Mi` request and `300m/384Mi` limit. Module pods have `activeDeadlineSeconds=2400`, a 30-minute pipeline timeout, explicit resources for build/tools containers, and one-CPU Gradle/Node limits; the gateway uses a 5400-second pod deadline and a 75-minute pipeline timeout. Backend Gradle stages use `ActiveProcessorCount=1`, `--max-workers=1`, and the Kotlin compiler in-process. Gradle containers may share the `jenkins-agent-cache` PVC, but each Gradle-based pipeline must mount a job-specific subPath. Rollout waiting stays centralized in `scripts/ci/wait-for-argocd-rollout.sh` through the scoped `dev-kubeconfig` credential. Release batches with four agents can saturate all four CI vCPUs; CPU saturation alone is not a rollback signal while host/prod health and CI memory remain healthy.

After Sprint 2 app PostgreSQL was added, Jenkins `dev-25` failed in `Backend tests` because Maven Central DNS resolution temporarily failed while the node was overloaded. During Sprint 4, Jenkins `dev-53` was `OOMKilled`. On 2026-06-27, parallel module builds caused OOMs and public outages. On 2026-07-16, even serialized API builds proved unsafe at the grown idle baseline: `api-dev-44` ran for 63 minutes, repeatedly lost its agent and ended with exit `137`; observed load1 reached `142.98`. The retry reached `MemAvailable=1.86%`, swap `1883Mi`, CPU about `100%`, I/O wait `57.97%`, and NodeNotReady.

AX41 Jenkins runs on the dedicated `playsay-ci` VM. The former shared-node capacity manager, watchdog, `capacity-guard` sidecars, state ConfigMap and Lease are removed and must not be recreated on dev, prod or CI. CI never scales product Deployments to obtain build capacity; the historical overload incidents above are retained only as the reason Jenkins was isolated.

Jenkins chart must keep `controller.overwritePlugins=true`. In chart `jenkins-5.9.22`, the rendered `apply_config.sh` can still contain interactive `yes n | cp -i ...` plugin copying; after a controller restart this can leave the init container in `CrashLoopBackOff` and Jenkins will serve `502` through host nginx because the service has no ready endpoints. `deploy-cluster-addons.sh` patches the Jenkins ConfigMap to use non-interactive `cp -f ...` after Helm upgrade and deletes `jenkins-0` only if it is already stuck in init `CrashLoopBackOff`. If `/jenkins/` returns `502` after a VPS reboot, check `kubectl -n jenkins get pod,endpoints` first; healthy Jenkins should be `2/2 Running`, have an endpoint, and return `403 Forbidden` or a login redirect through nginx.

Jenkins UI is configured through Helm and JCasC with root URL `https://jenkins.honey.school/`. It runs on dedicated `playsay-ci` and is exposed by AX41 edge nginx only to WireGuard `10.250.0.0/24`; public requests receive 403. The root-host proxy forwards `Host`, `X-Forwarded-Host`, `X-Forwarded-Port` and `X-Forwarded-Proto`; it must not set the old `/jenkins` prefix.

The `OpenAPI contract` check lives in `playsay-api-gateway-develop`. Test, `bootJar`, and `:api-gateway:exportOpenApi` run in one Gradle invocation; the following stage only verifies the committed file and archives it. Internal `backend/api-gateway/**` changes trigger API only. A commit that changes `contracts/openapi.yaml` triggers API plus web-app, so frontend generation follows actual contract changes instead of every gateway implementation edit.

The app DB migrate stages live in the module jobs. Jenkins itself does not mount DB Secrets. Through the scoped dev kubeconfig it creates a short-lived `playsay-migrate-*` Job and `playsay-migration-*` ConfigMap in `playsay-dev`; only that Job may read an approved dev DB Secret. Admission policy fixes Liquibase `5.0.3`, PostgreSQL JDBC `42.7.8`, command, volumes, security context and allowed Secret keys. The Job has no service-account token, is time-bounded, and is deleted with its ConfigMap after completion. Changelog-aware modules skip only when `GITHUB_BEFORE..GITHUB_AFTER` proves no change; vocabulary still runs idempotent migration for every deployable build. Keep service startup Liquibase disabled.

The JPA services `api-gateway`, `payment-service`, `registration-service`, and `email-service` keep `logging.level.org.hibernate.orm.connections.pooling=warn` so normal startup logs do not print Hibernate's database-info block with the secret-bearing JDBC URI. Do not lower this logger to `info` while `PLAYSAY_DB_JDBC_URL` contains credentials.

The dev `api-gateway`, `media-service`, `payment-service`, `registration-service`, and `email-service` charts give Spring Boot memory headroom while keeping CPU scheduling pressure low on the single-node dev VPS: `api-gateway` requests `50m / 384Mi`, `media-service` requests `50m / 256Mi`, `registration-service` uses the aggressive dev profile `25m / 96Mi` requests, `500m / 384Mi` limits, and `JAVA_TOOL_OPTIONS` with `InitialRAMPercentage=25` plus `MaxRAMPercentage=55`. Lower-priority `payment-service` and `email-service` are tighter: `25m / 64Mi` requests, `500m / 320Mi` limits, and `JAVA_TOOL_OPTIONS` with `InitialRAMPercentage=15`, `MaxRAMPercentage=45`, `MaxMetaspaceSize=128m`, `ReservedCodeCacheSize=32m`, and `ActiveProcessorCount=1`. If any low-priority service is `OOMKilled`, raise only that service to `128Mi` request and `512Mi` limit before deeper investigation. Dev `api-gateway` sets `SPRING_DATASOURCE_HIKARI_MAXIMUM_POOL_SIZE=8` so concurrent UI/WebSocket smoke traffic cannot exhaust a three-connection pool; the other dev JPA services plus `keyboard-service` remain at `3`. App PostgreSQL has `max_connections=50`; the observed baseline before this exception was 22 client/admin sessions, so the API increase still leaves at least 23 connections for Jenkins Liquibase migrations and ad-hoc diagnostics. Their dev strategy is `RollingUpdate` with `maxSurge=0/maxUnavailable=1`, accepting a short backend replacement window in dev to avoid a Jenkins `Wait for dev rollout` deadlock where the agent pod waits for a rollout that cannot schedule until the agent exits; re-check node memory/swap and PostgreSQL connection counts after Jenkins builds before raising the limits further. CloudNativePG keeps the same `50m/128Mi` requests and `500m/384Mi` limits, but its explicit liveness/readiness probes use 5-second timeouts and six failures at a 10-second period; `stopDelay=300` with `smartShutdownTimeout=60` prevents a transient Jenkins load spike from killing PostgreSQL after only three probe misses and prevents a failed smart shutdown from blocking recovery for the default 30 minutes.

The `Sprint 5 UI smoke` and `Sprint 6 Homework smoke` stages now live in `playsay-web-app-develop` after `web-app` rollout and the explicit runtime-capacity restore/readiness gate. They use `scripts/ci/run-ui-smoke.sh`, `mcr.microsoft.com/playwright:v1.56.1-noble`, install only the matching `playwright` Node package into `/tmp/playsay-ui-smoke`, reuse the browser binaries already in the image, and run `scripts/smoke/sprint5-ui-smoke.mjs` plus `scripts/smoke/sprint6-homework-smoke.mjs` against `https://online.play-and-say.ru`. Before workspace navigation both smoke suites dismiss the optional first-login passkey prompt through its stable `data-testid`, so the modal cannot intercept the workspace-switcher click. The classroom flow enters through `[data-testid='classroom-prejoin-join']`; when headless media checks remain incomplete, it accepts the explicit second-click warning before waiting for the live material surface, including after the classroom reload used by the reconnect check. The stages read only the required demo passwords from the `keycloak-dev-users` secret in the `jenkins` namespace and set `PLAY_SAY_SMOKE_FETCH_PASSWORDS=false`, so Jenkins never SSHes to the VPS or prints secret values. Keyboard frontend keeps its own browser smoke against `https://key.play-and-say.ru`.

The current critical-lesson smoke contract uses two isolated teacher/student browser contexts. Assignment and homework list changes must arrive without reload within 2 seconds; free-writing must preserve Latin/Cyrillic/paste/composition drafts across the 1-second autosave and reload. Shared material scroll, page and `image-focus` open/close/scroll must converge within 300 ms and 2% normalized offset without a feedback loop. Text must start top-left, remain visible over light/dark images, keep a manually dragged bottom edge after blur/reconnect, and merge simultaneous Y.Text edits. HTML-game form controls must work from either context. Screen-share manual verification must cover start, explicit stop, browser stop and double-click: no local `ScreenShare`/`ScreenShareAudio` publication may remain and the material workspace must return. Never choose the lesson tab in the browser picker.

The Sprint 6 homework/progress smoke creates a temporary published private material, creates standalone group homework for `student-demo` + `student-demo-2`, creates a single-student homework, verifies teacher UI due date/instructions and `0/N scored` without an initial `10/10`, verifies the single-student assignment has no group indicator, submits wrong answers as one student and correct answers as the other, verifies teacher group progress uses score/errors rather than status labels, resubmits improved answers, then creates homework from a completed lesson and confirms the completed live lesson is not joinable while the homework remains visible. The smoke pins demo profile `locale=en` before UI assertions and opens the compact workspace switcher through `data-testid="workspace-switcher-trigger"` before selecting a role-available `data-tab-id`; it does not depend on localized tab labels or assume that collapsed section cards are mounted. If `GET /api/assignments` returns `MATERIAL_NOT_FOUND`, check for active homework rows whose material was archived during prior smoke cleanup; current `api-gateway` must skip those rows in list endpoints so one stale assignment cannot break the teacher/student homework panels. Detail endpoints for such assignments may still return `404`.

Create the dev image pull secret after the first GHCR token is available:

```bash
read -r -p "GitHub username: " GITHUB_USERNAME
read -r -s -p "GitHub token: " GITHUB_TOKEN
echo
kubectl create namespace playsay-dev --dry-run=client -o yaml | kubectl apply -f -
kubectl -n playsay-dev create secret docker-registry ghcr-pull-secret \
  --docker-server=ghcr.io \
  --docker-username="$GITHUB_USERNAME" \
  --docker-password="$GITHUB_TOKEN" \
  --docker-email=dev@play-and-say.ru \
  --dry-run=client -o yaml | kubectl apply -f -
unset GITHUB_TOKEN
```


Current GitHub webhook for `playsay-platform` after the AX41 cutover:

- Payload URL: `https://hooks.honey.school/generic-webhook-trigger/invoke?token=<secret>`
- Content type: `application/json`
- Events: push
- GitHub hook id: `632315512`
- Status: `playsay-platform-dispatch-webhook` is the sole token-owning receiver and routes each accepted delivery to exactly one triggerless internal job, `playsay-platform-dispatch-develop` or `playsay-platform-dispatch-release`. Its filter is `^refs/heads/(develop|release/[0-9]+\.[0-9]+\.[0-9]+) (?!0{40}$)[0-9a-f]{40}$` over `$GITHUB_REF $GITHUB_AFTER`; deletion/tag/topic/free-form release events are rejected before routing.
- Secret: stored in Jenkins credential `github-webhook-token` and Kubernetes secret `playsay-jenkins-credentials:webhook-token`; the value is URL-encoded in GitHub and is never written to Git or evidence.
- Verification: GitHub ping delivery returned HTTP 200 on 2026-07-21.

Current GitHub webhook for `playsay-infra` -> ArgoCD refresh:

- Payload URL: `https://hooks.honey.school/argocd/api/webhook`
- Content type: `application/json`
- Events: push
- GitHub hook id: `636710711`
- Verification: GitHub ping delivery returned HTTP 200 on 2026-07-21.
- Secret: stored only in Kubernetes as `argocd/argocd-secret` key `webhook.github.secret`. Create or refresh it without printing the value:

```bash
./scripts/configure-argocd-webhook-secret.sh
```

When you are entering the GitHub webhook secret, read the value locally and do not paste it into chat, commits, shell history, or logs:

```bash
kubectl -n argocd get secret argocd-secret -o jsonpath='{.data.webhook\.github\.secret}' | base64 -d
```

Use the decoded value only in the GitHub webhook UI/API for `mednov-ai/playsay-infra`. This webhook wakes ArgoCD after Jenkins pushes a `values-dev.yaml` deploy commit, so module jobs normally use `ARGOCD_REFRESH_MODE=webhook`. Use `ARGOCD_REFRESH_MODE=annotate` only as a manual recovery path if the GitHub webhook is broken. When inspecting GitHub hook deliveries, print only id, event, status_code and delivered_at. Never print free-text status/response fields or the configured URL: historical errors may embed credential-bearing URLs. When updating a Jenkins hook URL, explicitly preserve `content_type=json`, `insecure_ssl=0`, active state and push events; verify an actual GitHub delivery plus old-token rejection after rotation.

Jenkins URL:

```text
https://jenkins.honey.school/
```

Jenkins API checks require authentication. Connect to `playsay-ci` through the AX41 jump host, keep credentials in remote shell variables, and use the local NodePort so neither value is printed:

```bash
ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 \
  -o IdentitiesOnly=yes \
  -o 'ProxyCommand=ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 -o IdentitiesOnly=yes -W %h:%p root@65.109.55.110' \
  playsay@10.60.0.40 '
set -euo pipefail
JENKINS_URL="http://127.0.0.1:32082"
JENKINS_JOB_NAME="playsay-platform-dispatch-develop"
JENKINS_USER="$(sudo kubectl -n jenkins get secret jenkins -o jsonpath="{.data.jenkins-admin-user}" | base64 -d)"
JENKINS_PASSWORD="$(sudo kubectl -n jenkins get secret jenkins -o jsonpath="{.data.jenkins-admin-password}" | base64 -d)"
curl -g -fsS -u "$JENKINS_USER:$JENKINS_PASSWORD" \
  "$JENKINS_URL/job/$JENKINS_JOB_NAME/api/json?tree=builds[number,displayName,building,result,timestamp,url]{0,10}" |
  jq -r ".builds[] | \"#\\(.number) \\(.displayName) building=\\(.building) result=\\(.result)\""
unset JENKINS_USER JENKINS_PASSWORD
'
```

The current agent SSH route is the explicit key and direct public AX41 jump host shown above; it never requires WireGuard. Use destination `playsay@10.60.0.20` for production Kubernetes diagnostics, `playsay@10.60.0.30` for dev, and `playsay@10.60.0.40` for CI/Jenkins. The old `146.103.126.15` controller is rollback-only and no longer receives GitHub webhooks; `89.124.113.223` is retired. Do not connect to either old address without an explicit owner request naming the legacy contour. Unauthenticated Jenkins API calls return a login redirect or `Authentication required`; that only means auth is missing, not that the job is down. For POST requests such as job reconfiguration or manual `buildWithParameters`, also request a crumb from `/crumbIssuer/api/json` and send the returned cookie plus crumb header. When a dispatcher build has several downstream results and only one module failed, retry that module job directly with the original `BRANCH_NAME`, `GITHUB_BEFORE`, and `GITHUB_AFTER` instead of rebuilding successful modules. Keep Jenkins passwords, crumbs, GitHub tokens, and kubeconfigs out of logs and chat.

The dev `jenkins-remote-deployer` ArgoCD application owns the scoped CI service account, rollout/read-only ArgoCD RBAC, Liquibase runner, and migration admission policies from `kustomize/jenkins-remote-deployer`. Change those permissions only through reviewed `playsay-infra/develop` commits and wait for that application to become `Synced / Healthy`; do not apply the kustomization directly. `scripts/create-dev-ci-kubeconfig.sh` only reads the reconciled service-account token and writes the protected kubeconfig after the ArgoCD application and service account exist.

## Headlamp Kubernetes UI

Headlamp is installed at:

```text
https://ops.play-and-say.ru:18443/headlamp/
```

Get the dev-admin login token:

```bash
ssh root@<server-ip> \
  "kubectl -n headlamp get secret headlamp-admin-token -o jsonpath='{.data.token}' | base64 -d"
```

This token is cluster-admin for the dev cluster. Keep Headlamp dev-only and do not reuse this pattern for staging/prod without proper OIDC/RBAC.

## Keycloak Dev Instance

Sprint 1 installed Keycloak in minimal mode. It was first deployed before the VPS upgrade and is still intentionally single-replica/non-HA in dev:

- ArgoCD app: `keycloak`;
- namespace: `keycloak`;
- chart: local wrapper `helm-charts/keycloak`; it renders the official Keycloak StatefulSet directly and keeps only `bitnami/postgresql` `16.6.6` as a dependency;
- Keycloak version: `26.7.1`, pinned to the reviewed multi-architecture `quay.io/keycloak/keycloak` digest in both value files;
- URL: `https://dev.ops.honey.school/keycloak/` in dev and `https://ops.honey.school/keycloak/` in production;
- service: NodePort `32084` on localhost through host nginx;
- PostgreSQL: chart-managed standalone PostgreSQL with a `4Gi` PVC;
- images: the supported upstream Keycloak image comes from Quay; the existing PostgreSQL `17.4` image remains `docker.io/bitnamilegacy/postgresql` so this migration preserves the database StatefulSet, service, secret and PVC without combining a database-engine upgrade with the identity upgrade;
- login theme: `playsay`, stored in Git under `helm-charts/keycloak/themes/playsay` and mounted into Keycloak by the wrapper chart as a ConfigMap volume. Theme caches are disabled in dev. The theme serves the approved Honey School main/reverse SVG logos, favicon and local Quicksand 400/500/600 fonts from its ConfigMap; the technical theme id remains `playsay`. The page syncs color mode with the SPA: `playsay_theme=light|dark|system` in the authorize URL sets `data-playsay-theme` and `data-playsay-resolved-theme` on `<html>`, while direct login links and `system` follow `prefers-color-scheme`; language dropdown links preserve the current `playsay_theme` parameter. Login is user-initiated by method: the neutral Honey School page renders username/email, password and the primary password submit from the first paint, with Passkey as a visible secondary action. Page load, locale/theme changes and password errors perform no WebAuthn call. Only explicit Passkey activation starts `mediation=optional`, after which the browser may offer a local, security-key or intentional other-device QR flow. Cancellation clears the status without hiding either method; unexpected failure keeps password and Passkey retry usable; unsupported WebAuthn hides only the optional Passkey region. Conditional autofill stays disabled until the supported-browser matrix proves that it cannot surface modal, biometric/PIN, security-key or QR UI before selection. The page keeps warm Honey School background accents, one hero heading and a quiet localized return link to `https://honey.school/`. The custom WebAuthn registration page never asks for a credential label: it submits a localized default. Desktop starts registration immediately with a visible fallback button; iPhone/iPad Safari shows the button first so `navigator.credentials.create` runs inside a user gesture. All custom visible theme texts live in Keycloak message bundles for `ru`, `en`, `de`, and `fr`; frontend `ui_locales` and the Keycloak language dropdown must change both `<html lang>` and visible copy.
- future brand verification after a rollout: request `/brand/logo/honey-school-logo.svg`, `/brand/logo/honey-school-logo-reverse.svg`, `/brand/icons/favicon.svg`, `/brand/fonts/Quicksand-Regular.woff2`, and `/site.webmanifest` from each public SPA/root-site origin; verify `200`, the expected SVG/font/manifest MIME types, and no Google Fonts request. Open the Keycloak login URL in light and dark mode and verify the corresponding main/reverse logo, localized Honey School copy and favicon while confirming the issuer remains `/realms/playsay`.
- theme rollout: the wrapper StatefulSet computes `checksum/playsay-theme` from the theme ConfigMap. Changes below `helm-charts/keycloak/themes/playsay/login` therefore roll the Keycloak pod without a manual restart.
- secrets: `keycloak-admin` and `keycloak-postgresql`, created manually in the cluster and never committed to Git.
- initial realm: `playsay`;
- initial realm roles: `STUDENT`, `TEACHER`, `ADMIN`;
- initial clients: `playsay-web` and `playsay-api`.

Configure or repair the dev realm after Keycloak is healthy:

```bash
./scripts/configure-keycloak-dev.sh
```

Configure optional Passkeys after the upgraded pod is healthy. The script changes only the passwordless WebAuthn policy and required-action switch; it does not mutate clients, roles or users and is safe to run repeatedly:

```bash
./scripts/configure-keycloak-passkeys.sh
```

### Shared lesson-link authentication rollout

Shared lesson links are additive and remain disabled in both environment value files until the complete dependency chain has passed acceptance. The link token is deterministic `HMAC-SHA-256` over protocol version, exact environment issuer, lesson id, link revision and key version. Dev and production must use independently generated 256-bit secrets in their own `playsay-lesson-access` secret; never copy a secret between guests or store its decoded value in Git, shell history, logs, evidence, or chat. The secret contains `hmac-secret-base64` for API Gateway and a separately generated `provider-token` for the Keycloak provider-to-registration-service channel. Run `LESSON_ACCESS_NAMESPACE=<environment-namespace> ./scripts/provision-lesson-access-secret.sh` on the matching guest; the idempotent script creates missing environment-local values without printing them and preserves an existing secret on repeat runs. Then verify only the key names and secret resource version. Rotation increments `lessonAccess.hmacKeyVersion`; changing only the version invalidates new starts from prior link revisions without exposing or storing raw link tokens.

The Keycloak provider is built from `backend/keycloak-lesson-authenticator/Dockerfile`. It pins Keycloak `26.7.1` by upstream digest, installs the versioned SPI JAR and runs `kc.sh build`. Promote only a reviewed custom image digest; do not switch the chart to a mutable tag. Before the first custom-image rollout, copy the environment-local `ghcr-pull-secret` into that environment's `keycloak` namespace without decoding or printing its `.dockerconfigjson`; the Keycloak chart references only that same-named local pull secret. Never copy this credential between environments. After the custom image is healthy, configure the conditional browser flow idempotently from the matching guest. The script obtains the provider token from the environment-local Kubernetes secret and does not print it:

```bash
KEYCLOAK_URL=http://127.0.0.1:32084/keycloak \
KEYCLOAK_LESSON_PROVIDER_NAMESPACE=<environment-namespace> \
KEYCLOAK_LESSON_REDEEM_URL=http://registration-service.<environment-namespace>.svc.cluster.local/api/provider/lesson-auth/assertions/redeem \
KEYCLOAK_LESSON_ISSUER=https://<environment-auth-origin>/keycloak/realms/playsay \
./scripts/configure-keycloak-lesson-access.sh
```

The script copies the ordinary browser flow once, adds the lesson assertion authenticator as `ALTERNATIVE`, keeps password/passkey login unchanged when no assertion is present, and sets remembered SSO idle and maximum lifetimes to 30 days. Run it only after the provider and registration redemption endpoint are deployed. Verify an ordinary password login and explicit Passkey login immediately afterward.

Roll out in this order, keeping `lessonAccess.enabled=false`: database backups; additive Liquibase migrations; registration and email services; collaboration disconnect endpoint; API Gateway; custom Keycloak image; conditional flow configuration; web application. Run isolated acceptance for reusable links, exact roster matching, generic email responses, Lobby approve/deny, kick/re-admit, reconnect, 30-day remember choice, current/all-device revocation, changed roster/schedule, cross-environment rejection and unchanged password/passkey fingerprints. Enable issuance in dev only after those checks. Production requires separate owner authorization, new environment-local secrets and the same gates. Rollback first disables issuance, then returns application images and browser-flow binding to their previous reviewed revisions; do not restore the legacy credential-mutating invite consume path. Restore the database only when reverting an incompatible Keycloak schema migration according to the existing Keycloak backup procedure.

Dev uses RP ID `dev.ops.honey.school`. Production must be run on `playsay-prod` with its own kubeconfig and RP ID. Use the guest-local Keycloak NodePort because the public edge intentionally exposes realm/OIDC routes but hides the master/admin endpoints required by this script:

```bash
KEYCLOAK_URL=http://127.0.0.1:32084/keycloak \
KEYCLOAK_WEBAUTHN_RP_ID=ops.honey.school \
./scripts/configure-keycloak-passkeys.sh
```

The policy enables supported Keycloak Passkeys with `conditional` mediation, required user verification/discoverable credentials, ES256+RS256, attestation `none`, and an enabled but non-default `webauthn-register-passwordless` action. Password login and the custom Honey School email-code password reset remain available. The SPA starts first-key registration through `kc_action=webauthn-register-passwordless:skip_if_exists`, uses the plain action for additional keys, and manages safe credential metadata through owner-only application endpoints in the Honey School profile. The browser is never linked to the Keycloak Account Console.

Before either Keycloak rollout, create the normal environment backup and verify the Keycloak custom-format archive with both `sha256sum -c` and `pg_restore -l`. The server performs its own schema migration during first startup. If startup, login, or passkey acceptance fails after that migration, scale Keycloak to zero, restore the pre-upgrade Keycloak database, return GitOps to the previous revision, and then bring the old pod back; image rollback without DB restore is not an accepted rollback.

Before rollout run `./scripts/test-keycloak-passkey-theme.sh`; it rejects the label prompt, verifies the iPhone/iPad registration gesture branch, proves initialization performs zero authentication calls, and covers explicit activation, duplicate-click protection, cancellation, failure, password-switch abort and unsupported WebAuthn. Then run `helm dependency build helm-charts/keycloak`, `helm lint helm-charts/keycloak -f helm-charts/keycloak/values-dev.yaml`, and `helm template keycloak helm-charts/keycloak -f helm-charts/keycloak/values-dev.yaml`; do not commit the downloaded `charts/*.tgz`. After rollout verify the pod image/readiness, discovery document, realm WebAuthn fields through the Admin API, password login, the once-per-browser setup offer, first and additional AIA registration, in-app rename/delete, cancellation, password reset fallback, and that a redirect without a newly persisted credential is reported as failure. In desktop Chromium and mobile WebKit verify that initial load, locale/theme changes and a wrong-password reload show the complete password form and never open native WebAuthn UI. With no Honey School credential on the device, password entry must remain uninterrupted; with a virtual/local credential, only the explicit Passkey button may open and complete the chooser; cancellation must leave password and Passkey retry usable. On a phone-only credential profile, verify no QR appears before explicit Passkey activation and that intentionally selecting another device then opens the browser QR flow. On real iPhone Safari verify that **Add passkey → Keycloak continuation button → native Face ID/Touch ID/passcode sheet → profile with one extra key** still completes without a silent bounce, then sign out and verify repeat login starts only after the explicit Passkey action. Also accept one real Touch ID or Windows Hello registration/login. These real-device checks are a required production regression gate. This theme-only login change has no database migration; rollback returns the Keycloak application/root revision to the previous numeric release, waits for the theme checksum rollout, then repeats password and explicit-Passkey smoke without restoring the database.

The script is idempotent. It creates/updates:

- realm `playsay`;
- realm login theme `playsay`;
- realm i18n: `internationalizationEnabled=true`, supported locales `ru`, `en`, `de`, `fr`, and default locale `ru`;
- realm roles `STUDENT`, `TEACHER`, `ADMIN`;
- public web client `playsay-web` with Authorization Code + PKCE redirects for `https://dev.online.honey.school` and `https://dev.key.honey.school`, the localhost origins declared by `configure-keycloak-dev.sh`, and direct access grants enabled for server-side managed-student invite exchange by `registration-service`;
- backend client `playsay-api`;
- dev users `student-demo`, `student-demo-2`, `student-demo-3`, `student-demo-4`, `teacher-demo`, and `admin-demo`.

Demo passwords are generated once and stored in the Kubernetes secret `keycloak-dev-users` in the `keycloak` namespace. Re-running the script adds any missing password keys without rotating existing ones. `configure-keycloak-dev.sh` also syncs the three passwords required by Jenkins Sprint 5/Sprint 6 smoke into a same-named secret in the `jenkins` namespace through `scripts/sync-keycloak-dev-users-secret.sh`; run that sync script directly if the `jenkins` namespace is recreated. Do not commit or print those values in shared logs. Retrieve a password only when needed from `playsay-dev` through the AX41 jump host, replacing the jsonpath key with the needed user:

```bash
ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 \
  -o IdentitiesOnly=yes \
  -o 'ProxyCommand=ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 -o IdentitiesOnly=yes -W %h:%p root@65.109.55.110' \
  playsay@10.60.0.30 \
  "sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n keycloak get secret keycloak-dev-users -o jsonpath='{.data.student-demo-password}' | base64 -d"
```

Check status:

```bash
ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 \
  -o IdentitiesOnly=yes \
  -o 'ProxyCommand=ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 -o IdentitiesOnly=yes -W %h:%p root@65.109.55.110' \
  playsay@10.60.0.30 \
  "sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n argocd get app keycloak && sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n keycloak get pods,pvc,svc"
```

Get the admin password only when needed:

```bash
ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 \
  -o IdentitiesOnly=yes \
  -o 'ProxyCommand=ssh -i /Users/evgeniymednov/.ssh/play_and_say_vps_ed25519 -o IdentitiesOnly=yes -W %h:%p root@65.109.55.110' \
  playsay@10.60.0.30 \
  "sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n keycloak get secret keycloak-admin -o jsonpath='{.data.admin-password}' | base64 -d"
```

Keep the dev instance single-replica, non-HA, and resource-limited even after the dev VPS upgrade.

After the first successful install on the original 2 vCPU / 4 GB VPS, observed usage was:

- Keycloak pod: about 470 Mi memory after startup;
- Keycloak PostgreSQL pod: about 40 Mi memory;
- node memory: about 2992 Mi / 76% by `kubectl top nodes`;
- host `MemAvailable`: about 768 Mi;
- swap: about 787 Mi used;
- disk `/`: about 18 Gi used out of 79 Gi.

This was tight but usable for Sprint 1 development. Re-check metrics after Jenkins builds and before teacher trials.

During Jenkins `dev-22` after adding UserProfile CRUD, the build completed successfully but the current VPS showed clear pressure: load average peaked around `6.6`, host `MemAvailable` dropped to about `411 Mi`, swap was about `809 Mi`, Kubernetes emitted a transient `NodeNotReady` event, and the external nginx path to `/jenkins` briefly returned `502` while Jenkins still answered through the local NodePort. Treat this as a warning signal, not yet a hard failure: no new app pods restarted and the rollout recovered cleanly.

## API Gateway Auth

`api-gateway` is a Spring Security OAuth2 Resource Server.

Public endpoints:

- `/hello`;
- `/actuator/health`;
- `/actuator/health/**`.
- `/livekit/webhook` is network-public to Spring Security but accepts only LiveKit-signed webhook payloads. It verifies the `Authorization: Bearer ...` JWT with the LiveKit API secret and the `sha256` raw body claim before recording attendance.

Protected endpoints:

- `/me` returns the current JWT profile: subject, username, email, name, and Keycloak realm roles.
- `GET /users/me/profile` returns the current app-level user profile.
- `PUT /users/me/profile` updates editable app-level fields: `displayName`, `locale`, `timezone`, and `learningGoal`.
- `DELETE /users/me/profile` resets editable app-level fields for the current user.
- `GET /admin/users` lists known app-level user profiles and requires the `ADMIN` role.
- `/admin/user-management/users|operations|students/*/teacher|delegations` provides the admin user-management facade.
- `/teacher/students|delegations` and `/teachers/directory` provide primary/delegated student management and the minimal active teacher directory.
- `GET/POST /schedule/lessons`, `GET/PUT/DELETE /schedule/lessons/{lessonId}` manage scheduled lessons.
- `POST /schedule/lessons/{lessonId}/room-token` returns a short-lived LiveKit join token for a teacher/admin or a student participant.

Sprint 2 moved UserProfile data out of the in-memory dev store into application PostgreSQL. Keycloak remains the source of identity and roles. `api-gateway` now stores the app-level profile fields in `app_user` and refreshes username, email, name, and roles from each JWT access.

### User management and delegation

No new deployment, ArgoCD application or Jenkins job is introduced. `api-gateway` owns `app_user.managed_by_teacher_user_id`, `teacher_delegation`, `teacher_delegation_student`, audit rows and background deletion operations. `registration-service` exclusively owns Keycloak Admin mutations. Deploy in this order: internal token wiring/endpoints, `api-gateway` Liquibase migration, `api-gateway`, then `web-app`.

Delegation periods are stored as instants converted from the primary teacher timezone (fallback `Europe/Moscow`); `ends_at` is exclusive at the next local day boundary. A substitute receives only student-scoped access. Schedule, classroom/collaboration, homework and AI Tutor enforce `PRIMARY_TEACHER`, `ACTIVE_DELEGATE`, `ADMIN` or `DENIED` server-side. A group lesson owned by the primary teacher can be started/completed by a substitute only when every participant is actively delegated.

Deletion is asynchronous and idempotent. `DELETE /api/admin/user-management/users/{subject}` returns `202` with an operation id; read `/api/admin/user-management/operations/{operationId}` until `COMPLETED` or `FAILED`. ADMIN and ADMIN+TEACHER have identical rights to delete other account types. Deletion does not require a replacement teacher; the legacy optional parameter is ignored for new operations. Self-admin deletion and removal of the last available administrator are refused. An `IN_PROGRESS` lesson involving the target as teacher or student blocks acceptance without terminating the lesson.

The checkpoint migration `2026-09-06-001-user-deletion-checkpoints.xml` adds `user_deletion_operation.stage` with `LEGACY` for existing rows. New operations persist `REQUESTED → SUSPENDED → LOCAL_CLEANED → DATA_PURGED → IDENTITY_DELETED → COMPLETED`. Deliver the registration-service suspension endpoint before gateway migration/application and web-app through normal CI/GitOps gates; do not run the migration manually. Accepted intent blocks old JWT access immediately. Suspension disables the exact Keycloak identity and logs out its sessions before cleanup. Cleanup detaches links without deleting other accounts, then performs downstream purge, Keycloak deletion and final anonymization in separate checkpoint transactions.

Recovery scans stale PENDING/RUNNING operations every 30 seconds. FAILED operations retain their checkpoint and local access block; after diagnosing the failed dependency, a newly confirmed DELETE resumes the same operation id. Reading status never resumes or retries deletion. Do not manually enable the identity after partial cleanup. A missing identity is accepted when replaying disable/logout/delete. Browser request timeouts (30 seconds per request, 60 seconds per polling attempt) do not cancel server work; use the known operation id to check the outcome and never infer completion from 202.

Before rollback to a gateway version without checkpoint support, verify there are no non-LEGACY operations whose status differs from COMPLETED, including FAILED. Such operations must be resolved with the checkpoint-aware version; old workers could replay incompatible cleanup and old JWT filters do not enforce the intent block. Keep the additive stage column during application rollback. Application rollback does not restore deleted personal data or Keycloak identities. Any recovery of data requires the separately approved backup/restore procedure, not automatic re-enablement.

Internal user-data purge endpoints are `DELETE /internal/user-data/{subject}` on `ai-tutor-service`, `vocabulary-service` and `keyboard-service`, all requiring `X-PlaySay-Service-Token`. They fail closed when the token is absent. `api-gateway` does not delete the Keycloak account until all three return `204`; a downstream failure leaves the operation `FAILED` for diagnosis/retry.

Deliver the vocabulary purge fix before enabling checkpoint-aware administrative deletion: the old creator-based practice deletion cascades into other learners' results. The new purge preserves shared practices and removes only the exact target's owner scope from plans/settings. Drain existing PENDING/RUNNING deletions before replacing old workers; do not allow mixed old/new deletion processors to handle the same operation during rollout.

Operational checks:

```bash
kubectl -n playsay-dev get secret playsay-registration -o jsonpath='{.data.service-token}' | wc -c
kubectl -n playsay-dev get deploy api-gateway registration-service ai-tutor-service vocabulary-service keyboard-service
```

Before promotion, run `sh scripts/validate-user-deletion-routing.sh` from the candidate checkout. The release finalizer also invokes it through the existing routing gate. It renders the API Deployment for both Argo CD destinations and checks the AI tutor, vocabulary and keyboard URLs against the corresponding Service in each namespace.

If a deletion stops at `LOCAL_CLEANED`, inspect the three URL variables on the ready API pod in the affected cluster and confirm that those Services have ready endpoints. For example, on the production guest:

```bash
kubectl -n playsay-prod get pods -l app.kubernetes.io/name=api-gateway -o json |
  jq -r '.items[] | .spec.containers[] | select(.name == "api-gateway") | .env[] |
    select(.name | test("^PLAYSAY_(AI_TUTOR|VOCABULARY|KEYBOARD)_SERVICE_BASE_URL$")) |
    [.name, .value] | @tsv'
kubectl -n playsay-prod get endpointslices -l 'kubernetes.io/service-name in (ai-tutor-service,vocabulary-service,keyboard-service)'
```

Record only the checkpoint, dependency and failure category in incident evidence, for example `LOCAL_CLEANED / ai-tutor-service / DNS`. After a routing correction has rolled out in a lesson-safe window, use the confirmed administrative deletion action to resume the affected non-legacy operation. Follow the same operation ID to `COMPLETED` and verify the target is absent from active users and Keycloak. Stop a batch if an operation fails. Returning to a revision with known incorrect routes requires keeping the batch stopped.

Do not decode or print the token during normal verification. Role/self/last-admin protections are application checks; Keycloak console changes bypass the app audit and should remain break-glass operations only.

Dev runtime configuration is passed through the Helm chart:

```yaml
auth:
  issuerUri: https://dev.ops.honey.school/keycloak/realms/playsay
  jwkSetUri: http://keycloak.keycloak.svc.cluster.local/keycloak/realms/playsay/protocol/openid-connect/certs
ai:
  openai:
    enabled: true
    existingSecret: playsay-openai
    apiKeyKey: api-key
    model: gpt-6.2-sol
    models:
      materialDraft: gpt-6.2-sol
      answerSuggestion: gpt-6.1-terra
      htmlGameMetadata: gpt-6.1-terra
    reasoning:
      materialDraft: medium
      answerSuggestion: low
      htmlGameMetadata: low
    baseUrl: https://api.openai.com/v1
database:
  existingSecret: playsay-app-db
  liquibaseEnabled: "false"
livekit:
  serverUrl: wss://dev.online.honey.school/livekit
  existingSecret: livekit-keys
  tokenTtlSeconds: "3600"
```

The issuer stays public because Keycloak puts that value into tokens. The JWKS URI is internal so `api-gateway` can validate signatures without routing through host nginx.

## OpenAI Material Drafts

Sprint 4 material authoring can run in two modes:

- `PLAYSAY_AI_PROVIDER=stub`: deterministic local draft generator, no external API call.
- `PLAYSAY_AI_PROVIDER=openai`: `api-gateway` calls the OpenAI Responses API and requests JSON Schema / Structured Outputs for the Play&Say material draft.

DEV and PROD use matching text model and effort pairs in Git. The workload-routing profile overrides the gateway model separately for full drafts (gpt-6.2-sol, medium), answers and HTML game metadata (gpt-6.1-terra, low). Each override falls back to OPENAI_MODEL (gpt-6.2-sol) when absent. The HTML game adapter uses gpt-6.2-sol with medium effort. Verify an adapted game against its original interactions before promotion. The DEV response limit is 8192 tokens and the PROD default is 120000. Both image providers use `gpt-image-2.5-flare` in DEV and PROD. The clients request `quality=low`, opaque PNG at 1024×1024, and validate the decoded image before publication. Previously saved images keep their original bytes and MIME types until explicitly regenerated. Backend startup rejects any effort outside `none|low|medium|high|xhigh|max`.

The Kubernetes secret `playsay-openai` contains only `api-key`. Dev and prod use separate OpenAI Platform projects and keys.

Create or update the environment's secret from an interactive terminal on the corresponding VM without printing the key. Set `TARGET_NAMESPACE=playsay-dev` on `playsay-dev` or `TARGET_NAMESPACE=playsay-prod` on `playsay-prod`:

```bash
set -euo pipefail

read -rsp "OpenAI API key: " PLAYSAY_OPENAI_API_KEY
echo

KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" create secret generic playsay-openai \
  --from-literal=api-key="$PLAYSAY_OPENAI_API_KEY" \
  --dry-run=client -o yaml | KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl apply -f -

unset PLAYSAY_OPENAI_API_KEY

KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" get secret playsay-openai
```

Expected verification output is `playsay-openai` with `DATA` equal to `1`. Do not decode or paste the secret value into chat, Git, logs, or docs. To verify only the key name without decoding its value:

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" \
  get secret playsay-openai -o go-template='{{range $key, $_ := .data}}{{printf "%s\n" $key}}{{end}}'
```

After deploying the chart, verify the non-secret configuration without printing credentials:

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" get deploy api-gateway \
  -o jsonpath='{range .spec.template.spec.containers[0].env[*]}{.name}={.value}{"\n"}{end}' | grep -E '^(PLAYSAY_AI_PROVIDER|OPENAI_MODEL|OPENAI_IMAGE_MODEL|OPENAI_(MATERIAL_DRAFT|ANSWER_SUGGESTION|HTML_GAME)_(MODEL|REASONING_EFFORT))='
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" get deploy game-adapter-service \
  -o jsonpath='{range .spec.template.spec.containers[0].env[*]}{.name}={.value}{"\n"}{end}' | grep -E '^OPENAI_(MODEL|REASONING_EFFORT|MAX_OUTPUT_TOKENS)='
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" get deploy vocabulary-service \
  -o jsonpath='{range .spec.template.spec.containers[0].env[*]}{.name}={.value}{"\n"}{end}' | grep -E '^PLAYSAY_VOCABULARY_(OPENAI_(MODEL|REASONING_EFFORT)|MEDIA_(GENERATOR|MODEL))='
```

Verify the operation-specific model/effort pairs above using `python3 scripts/test-ai-workload-routing.py` and the deployed image revision. Production uses its pinned numeric release until separately promoted. Check both service image revisions before enabling the model. The older gateway can still convert results to small JPEGs. In an authorized smoke test, reopen a legacy JPEG and a newly generated material image through the authenticated asset route. Verify a new vocabulary candidate through the reviewer route without publishing it as a shared asset. Confirm PNG, dimensions and opacity for both new images. Run authenticated smokes for material draft, answer suggestions, HTML-game metadata and vocabulary suggestions; record no prompt, user content or secret values.

### Homework evidence and first AI check

Status 2026-12-22: accepted on DEV and deployed to PROD as `release/01.008.14`. The first real PROD submission and its AI verdict are not verified yet. See the [delivery evidence](../migrations/ax41/evidence/20261222-release-01.008.14-homework-evidence.md).

The gateway records homework attempt evidence, a review state per recipient and a first AI check of submitted picture worksheets. The owner decided on 2026-12-21 that the AI check runs in PROD from the moment of delivery. Settings are in `helm-charts/api-gateway/values-{dev,prod}.yaml` under `ai.openai.homeworkScreening`. The model is `gpt-6.1-terra` with low effort, and the key is the existing `playsay-openai` secret.

Delivery order:

1. Apply gateway migration `2026-12-21-001-homework-evidence.xml` through the approved Jenkins migration stage on DEV and the bounded Liquibase Job on PROD. It only adds tables and columns. It also marks when evidence collection started and puts every already submitted material homework that has no review decision into the review queue.
2. Roll out `api-gateway`, then `web-app`. The previous web client keeps working with the new gateway, but sends no activity signals.
3. Ship the updated `specs/contracts/security-reliability.md` before the PROD rollout.

Render check before delivery:

```bash
python3 scripts/test-ai-workload-routing.py
```

Check the running configuration. This prints no secret:

```bash
KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl -n "$TARGET_NAMESPACE" get deploy api-gateway \
  -o jsonpath='{range .spec.template.spec.containers[0].env[*]}{.name}={.value}{"\n"}{end}' | grep -E 'HOMEWORK_SCREENING'
```

Check the queue. The query is read-only and returns counts only:

```sql
begin read only;
select status, count(*), min(created_at) as oldest from homework_screening_job group by status;
rollback;
```

Acceptance: a test student opens and closes one homework, submits one empty worksheet and one marked worksheet, and plays one HTML game. The teacher sees the evidence, the pending count, the empty mark, the AI note and the progress indicator, then accepts one work and returns another. Delete the test users through user management. Record no names, worksheet content, prompts or model output.

Switch the AI check off when it exposes data outside its contract, when its jobs mostly fail for more than 30 minutes, or when its cost is unexpected. Set `ai.openai.homeworkScreening.enabled: false` for the environment in Git and let ArgoCD roll the gateway. Submission and manual review keep working, and finished AI notes stay readable.

Roll back the images when submission fails or the homework tab does not open. Return `web-app` first, then `api-gateway`. Keep the new tables and columns: the previous gateway ignores them.

## Teacher material catalog and background classification

The API gateway's normal schema migration creates the search projection, page occurrence index, presentation history and resumable classification queue. Use the existing schema convergence procedure for the target environment. Uploads continue to use their existing material and asset IDs. There is no separate file-copy or AI migration command.

1. For a DEV pilot, record the approved material IDs and the teacher's baseline searches before enabling external classification. In the target gateway Helm values, set `materialCatalog.enrichment.pilotMaterialIds` to the approved UUID list. An empty list selects the full eligible collection. Set `maxCallsPerHour` and `maxCallsPerDay` under the same key to the approved pilot limits. Defaults are 24 and 96. Reservations, including failed attempts, count against a shared UTC hour and day.
2. The gateway discovers existing and changed material revisions while `playsay.scheduling.enabled` and `playsay.catalog.enrichment.enabled` are true. The default polling interval is 30 seconds and batch size is four. The image occurrence worker is independent and computes missing local hashes in bounded passes. External classification requires `materialCatalog.enrichment.externalEnabled: true` in the gateway chart and a configured OpenAI provider for this environment. The worker shares admissions between recent changes, older materials and pages already in progress. Keep source approval and image-byte verification in the application.
3. Monitor the gateway metric `playsay.catalog.enrichment.pages` by outcome and inspect aggregate job counts with the read-only query below. `WAIT_PROVIDER` can mean the provider is disabled or a quota is exhausted. `WAITING` includes saved lesson pages awaiting lesson completion. For the approved sample, compare searches and recommendations before and after the teacher's corrections. Record provider-reported usage and cost in the environment's AI project.
4. To pause new external requests, set `materialCatalog.enrichment.externalEnabled: false` in the target gateway Helm values. In-flight requests may finish. Search, existing classifications, teacher overrides and the usage history remain available. Restoring the setting resumes outstanding work from saved page progress. A classifier-version change schedules eligible revisions again while preserving teacher decisions. Expand the pilot scope only as part of the approved rollout.

```sql
SELECT state, count(*) FROM catalog_enrichment_job GROUP BY state ORDER BY state;
SELECT day_utc, reserved_calls, hour_utc, hour_calls FROM catalog_enrichment_budget WHERE singleton = 1;
```


**Classification budget.** Helm sets the environment ceilings under `materialCatalog.enrichment`: `maxCallsPerHour`, `maxCallsPerDay`, `maxUsdPerDay`, `maxUsdPerMonth`, and the per-million-token prices `inputUsdPerMillion`/`outputUsdPerMillion` for the model actually used (`model`, empty means `ai.openai.model`; DEV pilot: `gpt-6.2-sol`, `reasoningEffort: low`, $2/$10 per million tokens). Administrators view usage for the current hour, UTC day and month and set working limits no higher than the ceilings in the library's **Collection order** panel; zero pauses new requests. The queue reserves an upper estimate (6000 input + 2500 output tokens) before each request and replaces it with the provider-reported usage afterwards. Dollar figures are estimates from the configured prices, not OpenAI invoices: recheck the prices on the OpenAI pricing page whenever the model changes, and reconcile with the provider's usage dashboard during a pilot. With zero prices cost is not calculated and dollar limits do not restrict calls. Inspect totals read-only with `SELECT * FROM catalog_enrichment_usage ORDER BY hour_utc DESC LIMIT 48;` and the limits with `SELECT * FROM catalog_enrichment_settings;`.

**DEV pilot data (2026-12-09).** By owner decision, the 20 most recently changed non-archived classifiable study materials (no HTML-game-only materials, no lesson copies) of a single production teacher were copied once to DEV with their 18 own asset objects: `lesson_material` and `material_asset` rows only, no annotations, usage, favourites, lessons, enrichment or learner data. Procedure: a one-time RSA key and self-signed certificate were created in a `0700` temporary directory on `playsay-dev`; on `playsay-prod` a temporary script read the rows in a read-only transaction and the objects through in-pod `mc`, wrote `SHA256SUMS` and encrypted the tar with `openssl cms` to that certificate; the workstation relayed only ciphertext. On `playsay-dev` the bundle was decrypted, checksums verified, objects uploaded under the same keys (existing keys skipped) and rows inserted in one transaction with the owner mapped by Keycloak subject (existing IDs skipped). Result: 20 materials, 18 assets, 18 objects verified by SHA-256 after upload; the key, plaintext and ciphertext were deleted on both guests and the workstation. The IDs are the DEV `pilotMaterialIds`. Uploaded images are classified only after the owner confirms them as clean teaching images in the preview's clean-source section. This is not an environment synchronisation procedure; repeat it only under a new explicit decision.

**Collection order (vocabulary, review, inventory).** The governed vocabulary lives in the `catalog_vocabulary` table, seeded by the Liquibase changeset `2026-12-09-002-catalog-vocabulary`; administrators change it only through the library's **Collection order** panel (accept, merge as synonym, reject, rename), never by direct SQL in DEV or PROD. The same panel shows the read-only collection inventory and anonymous searches without results. Search misses keep the normalised term, entry point and counts only and are deleted after `playsay.catalog.search-miss-retention-days` (default 90). Capture the inventory before mass labelling, after it, and after the review-queue pilot; record the counts, not material content, in the release evidence. The changeset `2026-12-09-002-catalog-copy-origin` reindexes `material_catalog_text` once on PostgreSQL to record lesson-copy origin chains; include it in the candidate's schema-convergence check.

**Material storefront.** The changeset file `2026-12-10-001-material-storefront.xml` adds `catalog_enrichment_excluded_asset`, widens `catalog_enrichment_value.source`, and installs the PostgreSQL function that derives activity types from exercise structure, with a one-time backfill. Include it in the candidate's schema-convergence check. Deploy the gateway before the web app; the previous web app works with the new gateway. Classifier version `v3` schedules eligible revisions again, so check the classification budget before the rollout. Teachers confirm or exclude pictures on the library's sorting desk; do not write confirmations or exclusions by SQL. Inspect progress read-only:

```sql
SELECT source, count(DISTINCT material_id) FROM catalog_enrichment_value WHERE field = 'PURPOSE' GROUP BY source;
SELECT count(*) FROM catalog_enrichment_excluded_asset;
```

Rollback order: first set `materialCatalog.enrichment.externalEnabled: false` through GitOps and confirm the gateway has applied it, because the previous gateway does not read exclusions. Then return the web image, then the gateway image. Keep the table, the function and the stored values. Re-enable external classification only with a gateway that honours exclusions.
## Browser session recovery hotfix acceptance

The online browser recovery contract is documented in platform `docs/browser-session-recovery.md` and workspace `sign-in.md`. Keycloak expiry/revocation and lesson admission remain authoritative. Temporary renewal/API failure retains credentials; definitive rejection gets at most one silent OIDC attempt per episode and then explicit sign-in. An active classroom requires a user action before recovery navigation and is not automatically finished.

Before accepting this change on dev, record the exact platform commit/image and exercise both declared dev online origins with disposable accounts: expired local refresh with valid SSO, fully expired SSO, 429/5xx/deadline with Retry, concurrent REST/realtime renewal, logout/new-login racing old responses, foreground restoration, independent module failure and an active two-participant classroom. Verify the mounted room survives transient failure and any terminal-recovery navigation requires explicit continuation. For explicit continuation from an active room, require exactly one interactive authorization flow, no competing silent request, return to the same lesson route and unchanged shared lesson status. Persist the pending PKCE flow/state/verifier/return route before asynchronous cryptography, fence completion by credential generation, and retire pending recovery state only after verified identity. A late protected 401 must not replace an interactive flow with a silent request. Accept either the password form or an already valid SSO session for the interactive authorization flow. Also run the complete disposable registration/confirmation/password-reset/sign-in flow required for authentication changes, including old-password rejection and cleanup. Local synthetic browser routes prove frontend behavior only.

Use only allowlisted recovery outcomes, attempt counts and timings in evidence. The frontend summary is bounded local memory, not a new backend collector. Server diagnosis still correlates timestamps and sanitized Keycloak `REFRESH_TOKEN_ERROR` categories with nginx statuses and route probes; a match by network/browser characteristics is not account attribution. Do not export user identifiers, tokens, query strings, raw provider bodies or lesson content.

A numeric production fix candidate requires separately authorized promotion, current immutable GitOps evidence, fresh full security gates, the mandatory schema-convergence check even without a migration, both-origin recovery acceptance and the normal hotfix integration gate. Existing exceptions for other candidates do not automatically cover this hotfix. Rollback returns the web application to its previously verified numeric GitOps state, then checks password and explicit-passkey login on both production origins; this frontend change introduces no Keycloak/database rollback. Record source/resulting published develop SHAs, mapping where needed, semantic content and regression results for platform and affected infra documentation.

## Web App Auth

`web-app` uses Keycloak Authorization Code + PKCE with the public client `playsay-web`.

Dev defaults:

```text
VITE_AUTH_ISSUER=https://dev.ops.honey.school/keycloak/realms/playsay
VITE_AUTH_CLIENT_ID=playsay-web
VITE_AUTH_REDIRECT_PATH=/auth/callback
```

The production container serves the SPA through nginx. Requests to generic `/api/*` are proxied inside the `playsay-dev` namespace to `http://api-gateway/*`, so the browser calls the backend through the same origin `https://online.play-and-say.ru`. The specific media stream route `/api/media/video-playback-sessions/*` is handled before generic `/api/*` and proxies to `http://media-service/*` with buffering disabled. The same origin also carries WebSocket classroom sync at `/api/ws/lessons`; both the host nginx `online.play-and-say.ru` location and the web-app container nginx must pass `Upgrade` and `Connection` headers for websocket paths. The frontend calls `/api/me`, `/api/users/me/profile`, schedule endpoints, the LiveKit room-token endpoint, `/api/ws/lessons`, and media stream URLs through this same-origin route.

Current Sprint 1 UI verification points:

- login through Keycloak returns to `https://online.play-and-say.ru`;
- the user panel shows the current Keycloak identity and Play&Say roles;
- the role workspace changes between student, teacher, and admin demo users;
- the admin demo user sees the admin-only known profile list;
- logout clears local `sessionStorage` auth state and redirects through Keycloak logout.

Final Sprint 1 closure checklist:

```bash
# ArgoCD apps should be Synced / Healthy on the latest dev revision.
kubectl -n argocd get applications.argoproj.io playsay-dev-root api-gateway web-app keycloak

# Product pods should be ready and labelled with the latest Jenkins build, for example dev-24.
kubectl -n playsay-dev get pods --show-labels

# Public entrypoints should answer.
curl -k -I https://online.play-and-say.ru/
curl -k -sS https://online.play-and-say.ru/api/hello
curl -k -I https://ops.play-and-say.ru:18443/keycloak/
```

Manual auth checks:

- `student-demo`, `student-demo-2`, `student-demo-3`, and `student-demo-4` can log in, see the student workspace, `/api/me` and `/api/users/me/profile` return `200`;
- `teacher-demo` can log in, sees the teacher workspace, `/api/admin/users` returns `403`;
- `admin-demo` can log in, sees the admin workspace, `/api/admin/users` returns `200`;
- logout returns through Keycloak and clears the local browser session.

## Collaboration Service

Sprint 5 adds a Yjs websocket service for live individual and group lesson documents.

GitOps resources:

- ArgoCD app: `argocd-apps/dev/apps/collaboration-service.yaml`;
- Helm chart: `helm-charts/collaboration-service`;
- namespace: `playsay-dev`;
- image: `ghcr.io/mednov-ai/playsay-collaboration-service`;
- secret: `playsay-collaboration` in namespace `playsay-dev`.

The same `playsay-collaboration` secret is mounted into `api-gateway` and `collaboration-service`. It contains:

- `token-secret`: HS256 signing secret for backend-issued room tokens;
- `service-token`: header token used by `collaboration-service` when it persists room snapshots back to api-gateway.

Create or refresh it without printing values:

```bash
./scripts/sync-collaboration-secret.sh
```

`deploy-cluster-addons.sh` runs the sync script automatically when it exists. Do not commit or print the secret values.

Host nginx config is generated with a `/collab/ws` location under `online.play-and-say.ru`:

- public websocket URL: `wss://online.play-and-say.ru/collab/ws`;
- local NodePort target: `127.0.0.1:32086`;
- Kubernetes service: `collaboration-service` in `playsay-dev`.

The frontend receives short-lived room tokens from api-gateway, then opens `/collab/ws?room=<yjsDocumentId>&token=<token>`. The websocket service validates that the room query exactly matches token claims before joining the Yjs room. Snapshot persistence uses `PUT /schedule/lessons/{lessonId}/collaboration-documents/{documentId}/snapshot` with header `X-PlaySay-Collaboration-Service-Token`.

SDK v1 HTML games may open a second connection to the same URL with subprotocol `playsay-game-v1`. It is a separate TCP/TLS queue and accepts only the bounded game protocol; normal sockets reject game frames and game sockets never receive Yjs sync or awareness. Configure it with `collaboration.gameRealtimeMode`, rendered as `GAME_REALTIME_MODE=off|shadow|primary`: production/default remains `off`; AX41 dev remains in `shadow`, where the browser dual-publishes with event-id deduplication. The final 2026-08-06 client-pipeline comparison (`playsay-platform` `dc6b59d`, web build `web-dev-180`) used three 40-action runs per mode. `shadow` median produced `8.5 ms` combined client p95, `4.9 ms` local optimistic p95, zero transient React commits and about 9% loaded end-to-end improvement; `primary` produced about `8.9 ms`, `4.9 ms`, zero commits and only about 4% loaded improvement. Both modes had zero integrity or visual failures, but neither met the `6 ms` client and 10% loaded gates, so `primary` was not accepted and AX41 dev was restored to `shadow`. `primary` uses the fast lane while open and the existing ephemeral path on negotiation failure or disconnect. Roll back without data changes by setting the dev value to `off`, committing only that values change and waiting for the collaboration ArgoCD application to become `Synced/Healthy`.

Monitor `playsay_collaboration_game_active_connections`, `playsay_collaboration_game_messages_total`, `playsay_collaboration_game_bytes_total`, `playsay_collaboration_game_relay_duration_seconds`, `playsay_collaboration_game_websocket_buffered_bytes`, the existing buffered-bytes/backpressure metrics, pod restarts and memory. The socket disables per-message compression, enables TCP no-delay plus keepalive, and the AX41 edge `/collab/ws` location must keep both `proxy_buffering off` and `proxy_request_buffering off`. The in-process relay p95 target is below `5 ms`; ordered game messages are not dropped at the soft backpressure limit and a hard-limit close uses `1013` so the browser falls back and resynchronizes from the checkpoint.

Run the deterministic transport benchmark separately from AI generation:

```bash
PLAY_SAY_GAME_COMPARE_CANDIDATE=fixed \
PLAY_SAY_GAME_COMPARE_SAMPLES=40 \
PLAYWRIGHT_PACKAGE_DIR=/Users/evgeniymednov/.codex/tools/playwright \
node scripts/smoke/game-adaptation-compare.mjs

PLAY_SAY_GAME_COMPARE_CANDIDATE=ai \
PLAY_SAY_GAME_COMPARE_SAMPLES=40 \
PLAYWRIGHT_PACKAGE_DIR=/Users/evgeniymednov/.codex/tools/playwright \
node scripts/smoke/game-adaptation-compare.mjs
```

The fixed run compares the same DOM/CSS and mechanics as `LEGACY_PREDICTIVE` and manually authored `SDK_V1`; the AI run independently proves `mechanics-v3`. Both use isolated teacher/student sessions, both directions, 40 button, keyboard and range actions, idle plus parallel collaboration load, and write JSON with commit/build/time/runtime, raw payload-free trace, p50/p95/p99, stage counts, client outbound/inbound segments, React render/listener counters, long tasks, event-loop delay and screenshot/DOM/computed-style fingerprints. Repeat the fixed run three times and use the median. Require 40/40 actions of every kind, zero missing/duplicate/reordered reducer applications, no visual or DOM/style change, combined client outbound+inbound p95 at most `6 ms`, local optimistic p95 at most `8 ms` (hard maximum `32 ms`), zero React commits per transient action, server relay p95 below `5 ms`, no idle regression and at least 10% loaded end-to-end p95 improvement. Reconnect must converge to one revision within 3 seconds.

To isolate the fast path from `shadow` dual-publish overhead, change only AX41 dev to `primary` through the normal `playsay-infra/develop` commit and ArgoCD sync, run the three isolated comparisons, and always restore `shadow` through the same GitOps path after the measurement. Do not use a manual deployment patch and do not leave dev in `primary` merely because functional checks pass. If the client `6 ms` gate passes but loaded end-to-end improves by less than 10%, record network/socket transit as the remaining constraint and prepare a separate geographically close relay/WebRTC plan; do not alter game rules, timers, reducer, DOM or CSS to compensate.

Playwright MCP is an additional semantic/visual smoke tool, not a latency clock. Install it outside the repositories with official `@playwright/mcp@0.0.79`, restart Codex, and use isolated teacher/student browser sessions for accessibility snapshots, visible controls, activity rail, different viewport sizes, screenshots and reconnect. Keep numeric latency collection in the deterministic script so MCP/model RPC time cannot contaminate p50/p95/p99.

Smoke checks:

```bash
kubectl -n argocd get applications.argoproj.io collaboration-service api-gateway web-app
kubectl -n playsay-dev get pods -l app.kubernetes.io/name=collaboration-service
kubectl -n playsay-dev get secret playsay-collaboration
curl -k -I https://online.play-and-say.ru/collab/ws
```

Expected `curl` result is an HTTP response from the service path, not a full websocket session. Functional verification happens in the browser: teacher creates a group lesson, two students join, each student edits an individual document, everyone edits the group document, colored presence cursors appear, reconnect restores text and annotations, and finalize creates a normal material submission.

Automated Sprint 5 UI smoke and Sprint 6 homework smoke live in `playsay-platform`. Jenkins runs them automatically after updating dev image tags, using the Playwright smoke container and the `keycloak-dev-users` secret in the `jenkins` namespace. The same scripts can still be run locally with the agent Playwright install without adding Playwright to the app dependencies:

```bash
cd /Users/evgeniymednov/Documents/Projects/Play\&Say/playsay-platform
PLAYWRIGHT_PACKAGE_DIR=/Users/evgeniymednov/.codex/tools/playwright \
  ./scripts/smoke/sprint5-ui-smoke.mjs
PLAYWRIGHT_PACKAGE_DIR=/Users/evgeniymednov/.codex/tools/playwright \
  ./scripts/smoke/sprint6-homework-smoke.mjs
```

The Sprint 5 and Sprint 6 scripts default to the current AX41 dev contour (`https://dev.online.honey.school`, issuer `https://dev.ops.honey.school/keycloak/realms/playsay`) and obtain Keycloak Authorization Code + PKCE tokens as `teacher-demo`, `student-demo`, and `student-demo-2`. They read demo passwords from env vars in Jenkins or from the dev `keycloak-dev-users` Kubernetes secret through the AX41 jump host during local runs without printing them. Sprint 5 creates a temporary published private material, active group lesson and required collaboration documents through the API, then drives real browser classroom pages for teacher + two students; it verifies individual documents, teacher supervision/edit, group document sync, colored material-scoped cursors clipped to the lesson material surface, annotation sync after scroll/resize/reload, and finalize creating a normal material submission. Sprint 6 creates temporary homework material, standalone group/single assignments and lesson carry-over homework, then verifies homework UI, permissions, score/errors progress and resubmit. Both scripts clean up temporary lessons and archive temporary materials at the end.

## LiveKit Dev Video

Sprint 3 video work started early to make the platform demonstrable from the schedule screen.

GitOps resources:

- ArgoCD app: `argocd-apps/dev/apps/livekit.yaml`;
- Helm chart: `helm-charts/livekit`;
- namespace: `livekit`;
- image: `livekit/livekit-server:v1.11.0`;
- LiveKit secret name: `livekit-keys` in namespaces `livekit` and `playsay-dev`.
- coturn secret name: `coturn-auth-secret` in namespace `livekit`.

The dev chart runs one LiveKit pod with `hostNetwork: true` and `enableServiceLinks: false` on the current single-node VPS. `enableServiceLinks` must stay disabled because Kubernetes service env vars such as `LIVEKIT_PORT=tcp://...` conflict with LiveKit's own numeric `LIVEKIT_PORT` option. Host nginx proxies signaling through the product origin:

- public signaling URL: `wss://online.play-and-say.ru/livekit`;
- local signaling target: `127.0.0.1:7880`;
- LiveKit TCP fallback: `7881`;
- dev ICE UDP range: `50000-50020`.
- standalone TURN host: `online.play-and-say.ru:3478` over UDP/TCP;
- coturn relay UDP range: `49160-49200`.

The LiveKit API key/secret are generated or synced by:

```bash
./scripts/sync-livekit-secret.sh
```

`deploy-cluster-addons.sh` runs the sync script automatically when it exists. Do not commit or print the secret values. If the `livekit` namespace already has `livekit-keys`, the script reuses it and copies it to `playsay-dev` for `api-gateway`.

The standalone coturn shared secret is generated by the Ansible `coturn` role on the VPS:

```text
/etc/playsay/coturn-auth-secret
```

Sync the canonical 64-character hex value into Kubernetes before the LiveKit chart with TURN enabled syncs. The script removes CR/LF and rejects any other shape without printing the value:

```bash
./scripts/sync-coturn-secret.sh
```

`deploy-cluster-addons.sh` also runs the coturn sync script automatically. A changed Secret does not alter an already running pod environment, so schedule a no-room maintenance window and request the explicit restart:

```bash
./scripts/sync-coturn-secret.sh --restart-livekit
```

The LiveKit container defensively removes CR/LF and validates the secret again before writing `/tmp/livekit.yaml`. Do not print the file content or decoded Kubernetes value. If UFW or another firewall is later enabled, allow `3478/tcp`, `3478/udp`, and `49160:49200/udp`.

The LiveKit chart sends webhooks to the internal api-gateway service:

```text
http://api-gateway.playsay-dev.svc.cluster.local/livekit/webhook
```

`api-gateway` handles `participant_joined` and `participant_left` by updating `lesson_participant.joined_at`, `left_at`, `attendance_status`, and setting the lesson to `IN_PROGRESS` on first join. The controller accepts `application/json` and `application/webhook+json` as raw bytes, verifies the JWT `sha256` claim against those exact bytes, and only then decodes JSON. The endpoint is hidden from the public OpenAPI contract and must not be called manually without a valid LiveKit webhook signature.

Host nginx config is generated with a `/livekit/` location under `online.play-and-say.ru`, and the main `location /` must also pass WebSocket upgrade headers so `/api/ws/lessons` can reach the web-app container and then `api-gateway`. After changing the script on an existing server, rerun the add-ons script or manually verify the rendered host config:

```bash
nginx -t
systemctl reload nginx
```

Smoke checks:

```bash
kubectl -n argocd get applications.argoproj.io livekit api-gateway web-app
kubectl -n livekit get pods -o wide
kubectl -n playsay-dev get secret livekit-keys
kubectl -n livekit get secret coturn-auth-secret
systemctl status coturn --no-pager
ss -lntup | grep -E ':(3478|7880|7881)\b'
curl -k -I https://online.play-and-say.ru/livekit/
```

Verify TURN authentication with an actual allocation, not only an open port. Keep the secret in a transient shell variable and never enable verbose output:

```bash
set -e
COTURN_SMOKE_SECRET="$(tr -d '\r\n' </etc/playsay/coturn-auth-secret)"
turnutils_uclient -W "$COTURN_SMOKE_SECRET" -p 3478 -n 1 -c 127.0.0.1
unset COTURN_SMOKE_SECRET
```

The command must exit `0`, coturn logs must not contain `Cannot find credentials`, and a cross-network browser check must show a selected `relay` ICE candidate when relay-only policy is forced in the diagnostic client. Also confirm normal Play&Say calls prefer a healthy direct path when available.

For a functional check, log in to `https://online.play-and-say.ru` as a teacher, create or reuse a scheduled lesson with `student-demo`, `student-demo-2`, and `student-demo-3` as participants, and enter the classroom. Before students open the room, teacher/admin must see one persistent placeholder tile per assigned student with “not connected yet”; a student must never receive that presence map. Log in as each student in a separate browser profile and confirm the teacher tile changes `OFFLINE → ONLINE`. Open the classroom URL as a student: the branded pre-join must appear without creating a LiveKit participant, and the teacher tile must change to “checking connection”. Allow camera/microphone permissions, verify the camera preview and choose the intended input/output. Hold the sound button for `0.3–5` seconds, speak, release it, listen to the automatically played recording and confirm “yes, I hear”; the live meter is informational and background noise alone must not mark the microphone ready. Where supported, verify playback follows the selected output; otherwise it must use the system output. Changing either audio device must reset the check. A short/failed/skipped recording must show a warning and still allow the explicit second-click entry. Device choices survive reload, while pre-join appears before every entry.

Repeat pre-join at `1280×720`, `1440×900`, and a phone viewport. At `1280×720`, the join button must remain visible, the result area must not resize when the hearing confirmation appears, and the page must not jump upward. Only after entry confirmation may the room-token request run and LiveKit connect. The teacher’s placeholder must then be replaced by the real LiveKit participant with no duplicate; in an individual lesson the absent student is the main tile and local teacher video is PiP, while a group lesson shows every assigned student. In the room, verify microphone/camera device menus can switch inputs without leaving, the page does not scroll, and controls expose microphone/camera/screen share according to participant permissions. Finally close/reopen the student WebSocket and confirm `ONLINE` is restored; with two student tabs, one tab in pre-join keeps the aggregated state at `CHECKING_DEVICES` until it leaves.

For screen-share audio, use macOS 14.2+ and a current Chrome/Edge profile. Start full-screen sharing with `Share system audio` enabled in the browser picker: the first capture must request the macOS `Screen & System Audio Recording` permission, and after permission is granted Chrome must be restarted if macOS requests it. The remote participant must hear shared media once while microphone audio remains independent, and the remote voice must not loop back as echo. Repeat with browser audio sharing disabled and confirm the localized macOS no-audio warning appears; its reselect action must stop both existing publications and reopen the picker, where enabling system audio produces both `ScreenShare` and `ScreenShareAudio`. Also repeat with another Chrome tab and `Share tab audio`. If student autoplay is blocked, the compact start-media control must make the published screen audio audible. Finally stop sharing through both the Play&Say button and Chrome UI and confirm screen video/audio publications and the warning disappear. In Safari, confirm video-only sharing continues and shows the Safari-specific Chrome/Edge recommendation. At `1280×720` and `1440×900`, the warning and action must stay above the controls without resizing the classroom or covering the primary video.

## Application PostgreSQL

Sprint 2 starts the application database on the same dev VPS. It was introduced before the later VPS upgrade, and the database setup remains intentionally small until the first teacher trial proves that more capacity is needed.

GitOps applications:

- `cloudnative-pg`: CloudNativePG operator `1.29.1`, installed from a local Kustomize overlay pinned to the upstream tag `v1.29.1`;
- `app-postgres`: Play&Say application PostgreSQL cluster, rendered from `helm-charts/app-postgres`.

Dev shape:

- namespace: `playsay-data`;
- cluster name: `playsay-postgres`;
- PostgreSQL image: `ghcr.io/cloudnative-pg/postgresql:17.6-system-trixie`;
- instances: `1`;
- storage: `2Gi` PVC;
- requests/limits: `50m/128Mi` requests, `500m/384Mi` limits;
- database: `playsay`;
- owner: `playsay_app`.

Check status:

```bash
kubectl -n argocd get applications.argoproj.io cloudnative-pg app-postgres
kubectl -n cnpg-system get pods
kubectl -n playsay-data get cluster,pods,pvc,secrets
kubectl -n playsay-data get svc
```

CloudNativePG generates database credentials as Kubernetes secrets. Retrieve values only when needed for wiring an application or a manual smoke test; do not paste them into chat, Git, shell history snippets, or documentation.

Because `app-postgres` runs in `playsay-data`, while `api-gateway` runs in `playsay-dev` and Jenkins agents run in `jenkins`, copy the generated application connection secret into those namespaces after the database is healthy:

```bash
./scripts/sync-app-db-secret.sh
```

The script copies `playsay-postgres-app` from `playsay-data` into `playsay-app-db` in `playsay-dev` and `jenkins`, using the source secret's `fqdn-jdbc-uri` as the target `jdbc-uri`. It handles secret values through temporary files and does not print them. Re-run it if CloudNativePG rotates the application password or if a namespace is recreated.

`api-gateway` uses this secret through Helm env vars:

- `PLAYSAY_DB_JDBC_URL` from `playsay-app-db` key `jdbc-uri`;
- `PLAYSAY_DB_USERNAME` from key `username`;
- `PLAYSAY_DB_PASSWORD` from key `password`;
- `PLAYSAY_LIQUIBASE_ENABLED=false` in the runtime pod.

Keep the CloudNativePG operator overlay less aggressive than the upstream default: `--max-concurrent-reconciles=2`, `500m/256Mi` limits, and 5-second probe timeouts. The upstream `100m` CPU limit plus 1-second probes repeatedly lost leader election while Jenkins was building `dev-28` on the original 2 vCPU / 4 GB VPS.

Useful connection endpoints inside the cluster:

- read/write service: `playsay-postgres-rw.playsay-data.svc.cluster.local:5432`;
- read-only service: `playsay-postgres-ro.playsay-data.svc.cluster.local:5432`;
- database: `playsay`;
- app user: `playsay_app`.

Initial Sprint 2 schema is owned by `api-gateway` changelogs:

- changelog root: `backend/api-gateway/src/main/resources/db/changelog/db.changelog-master.xml`;
- first changeset: `2026-05-24-001-create-sprint2-domain-tables`;
- tables: `app_user`, `student_profile`, `teacher_profile`, `course`, `lesson_template`, `lesson`, `lesson_participant`, `assignment`, `submission`;
- `/users/me/profile` persists editable fields in `app_user` instead of memory.

Manual migration smoke path, matching Jenkins network and secrets:

1. Ensure `playsay-app-db` exists in `jenkins` by running `./scripts/sync-app-db-secret.sh`.
2. Start a temporary pod in `jenkins` with `liquibase/liquibase:5.0.3`.
3. Copy the `db/changelog` directory into the pod.
4. Download PostgreSQL JDBC driver `42.7.8`.
5. Run `liquibase status --verbose` and `liquibase update`.

On 2026-05-24 this path applied one pending changeset successfully and the expected tables appeared in `public`.

After enabling this database, re-check VPS pressure:

```bash
uptime
free -m
kubectl top nodes
kubectl top pods -A | sort -k3 -h | tail -n 20
```

## Optional Separate Server Bootstrap

Install Ansible dependencies:

```bash
cd playsay-infra/ansible
ansible-galaxy collection install -r requirements.yaml
```

Create inventory:

```bash
cp inventories/dev/hosts.yaml.example inventories/dev/hosts.yaml
```

Edit `inventories/dev/hosts.yaml`:

- `ansible_host`
- `public_ipv4`
- `ansible_ssh_private_key_file`
- `dev_domain`

Run bootstrap:

```bash
cd playsay-infra
./scripts/new-server.sh dev
```

## Optional Local kubectl

Local kubeconfig is not required for initial bootstrap. It is useful later for diagnostics:

```bash
mkdir -p ~/.kube/configs
scp playsay@<server-ip>:/home/playsay/.kube/config ~/.kube/configs/playsay-dev
export KUBECONFIG=~/.kube/configs/playsay-dev
kubectl get nodes
```

If the k3s API is not exposed publicly, create an SSH tunnel and replace the kubeconfig server URL with `https://127.0.0.1:6443`.

## Optional Separate Cluster Add-ons

```bash
export PLAYSAY_DOMAIN=dev.example.com
export LETSENCRYPT_EMAIL=admin@example.com
export ARGOCD_HOST=argocd.dev.example.com
export HEADLAMP_HOST=headlamp.dev.example.com
export OPS_HOST=ops.play-and-say.ru
export OPS_PORT=18443
export OPS_TLS_MODE=auto
# Optional CIDRs, for example Amnezia VPN subnet and/or fixed admin IP.
export OPS_ALLOW_CIDRS=
export INSTALL_JENKINS=true
export INSTALL_INGRESS_NGINX=false
export INSTALL_CERT_MANAGER=false
export CONFIGURE_HOST_NGINX=true

./scripts/deploy-cluster-addons.sh dev
```

## ArgoCD

Initial admin password:

```bash
kubectl -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath='{.data.password}' | base64 -d
```

Open:

```text
https://argocd.dev.example.com
```

## Upgrade VDSina VPS

Upgrade completed on 2026-05-24 after Sprint 2 CI pressure. Current dev VPS shape:

- CPU: 4 vCPU
- RAM: 8 GB
- Disk: 160 GB NVMe
- Traffic: 32 TB

The root disk still needed an in-guest online resize after the provider-side upgrade.

Baseline metrics captured before Sprint 1 on the original 2 vCPU / 4 GB / 80 GB VPS:

- CPU: about 5% from `kubectl top nodes`;
- Kubernetes memory: about 2702 Mi / 69%;
- host memory: 3.8 Gi total, 2.6 Gi used, 1.3 Gi available;
- swap: 2.0 Gi total, 754 Mi used;
- disk `/`: 79 Gi total, 16 Gi used, 61 Gi available;
- largest local dirs: `/var/lib/rancher` about 7.6 Gi, `/var/log` about 1.3 Gi, `/var/lib/docker` about 108 Mi.

Historical upgrade triggers:

- Keycloak/PostgreSQL or Jenkins builds start causing OOM kills or pod restarts;
- `MemAvailable` stays below about 500 Mi during normal idle/dev usage;
- swap stays above about 1 Gi and the UI/builds become painfully slow;
- Jenkins builds repeatedly cause transient `NodeNotReady` or external `/jenkins` `502` errors;
- the first teacher trial conference needs a more stable environment.

The VDSina panel flow was:

1. Open the server configurator.
2. Increase resources:
   - actual Sprint 2 upgrade: 4 vCPU / 8 GB / 160 GB
   - future Sprint 4+: 8 vCPU / 16 GB / 160+ GB if needed
3. Apply changes and let the server reboot.
4. Expand the root partition and filesystem on the VPS:

```bash
growpart /dev/vda 1
resize2fs /dev/vda1
```

Before the in-guest resize, the provider disk was already `160G`, but `/dev/vda1` and `/` were still about `80G`. After the resize:

- `/dev/vda1`: `160G`
- `/`: ext4 `158G`, about `23G` used and `129G` available

5. Verify:

```bash
kubectl get nodes
kubectl get pods -A
df -hT /
free -h
systemctl is-active nginx k3s docker
nginx -t
```

After the resize, `nginx`, `k3s`, and `docker` were active, `nginx -t` passed, ArgoCD apps were `Synced / Healthy`, and the deployed `api-gateway` / `web-app` pods were ready on build `dev-28`.

Also run the post-install verification checklist above after any future reboot or resize, including the public site, Amnezia Docker containers, nginx syntax, ops UI, and `online.play-and-say.ru`.

## Dev Backup Stub

Sprint 1 keeps backups intentionally simple until real production data exists.

Backup scope:

- Keycloak PostgreSQL database;
- application PostgreSQL database once the platform database is introduced.

Storage target:

- local directory on the dev VPS, for example `/var/backups/playsay`;
- files must not be committed to Git or copied into the workspace;
- external S3/restic storage for database dumps is deferred until real user data or staging/prod hardening; material assets already live in dev MinIO and must be included in the real backup plan before production data.

Expected backup shape:

```bash
mkdir -p /var/backups/playsay
pg_dump "$KEYCLOAK_DATABASE_URL" > "/var/backups/playsay/keycloak-$(date +%F-%H%M%S).sql"
pg_dump "$PLAYSAY_DATABASE_URL" > "/var/backups/playsay/playsay-$(date +%F-%H%M%S).sql"
```

Use Kubernetes secrets or pod environment variables to obtain database connection details. Do not paste database passwords into chat, Git commits, shell history snippets, or documentation.

## Disaster Recovery Drill

1. Create a fresh VPS.
2. Run `./scripts/bootstrap-dev.sh --ip <new-ip> --domain dev.example.com --email admin@example.com`.
3. Switch DNS to the new IP.
4. Let ArgoCD restore Git-defined applications.
5. Restore Keycloak and application PostgreSQL dumps from `/var/backups/playsay` when those databases exist.
6. Run the post-install verification checklist above.

Before real student/teacher data appears, replace the local-only backup target with off-server storage and test a full restore.

## Rollback

Application rollback is GitOps-based:

```bash
cd playsay-infra
git revert <bad-commit>
git push
```

ArgoCD will sync the reverted state.

## Game Adapter Service

`game-adapter-service` is a stateless internal Node.js service deployed by ArgoCD from `helm-charts/game-adapter-service`. It has no database and no public ingress. `api-gateway` calls `http://game-adapter-service` with the shared token from secret `playsay-game-adapter`; the adapter reads the OpenAI key from the existing `playsay-openai` secret. The workload-routing profile selects `gpt-6.2-sol` with reasoning effort `medium`. Do not place either secret value in Helm values, Jenkins parameters, logs, or chat.

The runtime image includes system Chromium and `playwright-core`. Each generated game is checked fail-closed before it can become `READY_FOR_REVIEW`: original and candidate run offline with the same seed/viewport, each physical validation input must emit exactly one declared semantic action, observable DOM/control state must remain equivalent, source CSS declarations must not change, and runtime/network/action-rate checks must pass. The current validator version is `mechanics-v3`. A range step uses `{kind:"set-range",selector:"#speed",value:"3"}`, validates the original `min/max/step`, dispatches `input` then `change`, and still requires exactly one semantic action. Failed validation persists only a bounded code/version/mechanics flag in the existing JSON report; it never stores source HTML, selectors or action payloads. Rows validated by v2 become `REVALIDATION_REQUIRED`; applied rows are not automatically rolled back. The pod runs as UID/GID `10001` with a read-only root filesystem; Chromium writes only to the `runtime-tmp` `emptyDir` mounted at `/tmp/playsay`. Keep the default runtime request `250m/256Mi`, limit `1 CPU/1Gi`, and `emptyDir.sizeLimit=256Mi` unless measurements justify a change. Building the Debian+Chromium layer requires the dedicated Game Adapter Kaniko container request `512Mi` and limit `2Gi`; the previous `1Gi` limit was OOM-killed while snapshotting the installed Chromium packages.

The same service exposes deterministic `POST /internal/html-game-optimizations` for upload-time embedded PNG/JPEG/WebP reduction. It uses the same internal token but no OpenAI or Chromium call, accepts a 24-MiB JSON envelope, enforces a 30-second deadline and retains the adaptation route's 7-MiB limit. Gateway invokes it only after the raw 20-MiB and HTML checks, validates `embedded-raster-v1` aggregate accounting, revalidates returned HTML and stores exactly one final asset. Existing assets are not backfilled. A required optimizer failure is fail-closed: `MATERIAL_HTML_GAME_IMAGE_INVALID` is terminal for that file and `MATERIAL_HTML_GAME_OPTIMIZATION_UNAVAILABLE` is retryable; neither creates partial material or lesson state.

For SDK adaptation the authenticated cluster-only route still receives the canonical game so the service can run full source/candidate Chromium comparison. Before any OpenAI request, `game-adapter-service` replaces threshold-triggering contiguous base64 image/audio data URIs with opaque in-memory placeholders (256 KiB individual or 1 MiB aggregate; no whole-game 3-MiB trigger). OpenAI receives only the reduced HTML. The service requires every issued placeholder exactly once and unchanged, restores canonical media byte-for-byte, then runs static, runtime and `mechanics-v3` validation on the complete game. The bounded manifest is never persisted, logged, returned or sent to OpenAI. `ADAPTED_HTML_MEDIA_INTEGRITY_INVALID` / public `GAME_ADAPTER_MEDIA_INTEGRITY_INVALID` is terminal and creates no adapted asset or material mutation.

Create or reconcile the service token before the first ArgoCD sync:

```bash
cd playsay-infra
./scripts/sync-game-adapter-secret.sh
```

The script preserves an existing token and updates only the named modern cluster namespace. It must not be run against the legacy VPS or either protected `legacy/play-and-say-vps` branch. The application is internal-only, so no nginx route, DNS record, browser CORS origin, or WebSocket permission is required. Classroom collaboration continues over `wss://dev.online.honey.school/collab/ws`, direct production `wss://online.honey.school/collab/ws`, and the Selectel production alias `wss://online.honeyschool.ru/collab/ws`; the root `honeyschool.ru` landing does not host classroom WebSockets.

Install/update the Jenkins job after the infra commit is present:

```bash
./scripts/configure-jenkins-jobs.sh
```

`playsay-game-adapter-service-develop` tests and builds `@playsay/game-sync` first, then tests/builds the adapter, builds the runtime image and updates `helm-charts/game-adapter-service/values-dev.yaml` with an immutable digest. Changes in `frontend/game-sync-sdk/**` intentionally route to both the adapter and web-app because the iframe bridge and injected SDK must use the same protocol. Changes in `frontend/game-adapter-service/**` route only to the adapter.

After rollout, verify only resource presence and health; never print secret data:

```bash
kubectl -n playsay-dev get secret playsay-game-adapter playsay-openai
kubectl -n playsay-dev rollout status deploy/game-adapter-service
kubectl -n playsay-dev get svc game-adapter-service
kubectl -n playsay-dev port-forward svc/game-adapter-service 18088:80
curl -fsS http://127.0.0.1:18088/actuator/health
```

For optimizer diagnostics, use a synthetic non-sensitive fixture through the normal authenticated upload API; do not send uploaded HTML or the service token directly from the shell. Confirm asset metadata reports a bounded `imageOptimizationStatus`, policy, byte counts and image counts, then inspect only aggregate metrics and safe log fields:

```bash
kubectl -n playsay-dev logs deploy/game-adapter-service --since=15m | grep -E 'html_game_image_optimization'
kubectl -n playsay-dev logs deploy/api-gateway --since=15m | grep -E 'HTML game image optimization'
kubectl -n playsay-dev logs deploy/game-adapter-service --since=15m | grep -E 'game_adaptation_media_protection'
kubectl -n playsay-dev describe pod -l app.kubernetes.io/name=game-adapter-service | grep -E 'OOMKilled|Evicted|runtime-tmp'
```

Never add `-x`, print pod environment variables, response bodies, data URIs, prompts, placeholder tokens, digests or Secret contents while diagnosing these routes. Media-protection logs are accepted only when they contain status, canonical/reduced byte counts, extracted bytes, resource count and a safe failure code. Health proves only process readiness; dev acceptance requires a synthetic large-image/audio adaptation proving the provider request has no extracted payload, followed by material-preview and classroom rendering of the restored result. Roll back through GitOps by restoring both prior gateway and game-adapter image digests together. Already optimized self-contained assets remain valid and require no data rollback; disabling media protection reverts only future adaptation requests and does not require a manifest migration because manifests are never persisted.

For a rollout smoke, inspect the pod without printing environment values, then submit one known fixture through `api-gateway` and confirm that the job reaches `READY_FOR_REVIEW` only with `mechanicsValidation=PASSED`, `validatorVersion=mechanics-v3`, matching source hash, and report checks including `one-action-per-intent`, `range-min-max-step`, `range-input-change-order` and `source-differential` when a slider exists. Submit a fixture that changes a score/lane delta or CSS animation duration and confirm terminal `GAME_ADAPTER_MECHANICS_CHANGED`. A malformed manifest/runtime action or mechanics divergence is terminal (`FAILED`) and must not be automatically retried; OpenAI 429/5xx and unavailable Chromium are retryable. Existing rows without `mechanics-v3` must show `REVALIDATION_REQUIRED`; use the material editor revalidate action, which creates a new job from the original immutable asset without replacing the current block. Check validator failures with:

```bash
kubectl -n playsay-dev get pod -l app.kubernetes.io/name=game-adapter-service
kubectl -n playsay-dev logs deploy/game-adapter-service --since=15m | grep -E 'VALIDATION|RUNTIME_VALIDATOR|ACTION_RATE|GAME_MECHANICS_CHANGED|ACTION_CARDINALITY'
kubectl -n playsay-dev describe pod -l app.kubernetes.io/name=game-adapter-service | grep -E 'OOMKilled|Evicted|runtime-tmp'
```

If OpenAI or Chromium is unavailable, new adaptation jobs retry and then fail without affecting existing games. Do not stop the classroom, collaboration service, Docker, Amnezia, old VPS, or any public site as a recovery action. Existing `SDK_V1` and legacy fallback games continue to run because AI is never used during a lesson. Roll back the service through the infra Git commit/digest; an applied game adaptation is rolled back independently from the material editor, which restores the original immutable asset.

## AI Tutor Service

`ai-tutor-service` разворачивается ArgoCD из `helm-charts/ai-tutor-service` в `playsay-dev`. `web-app/nginx.conf` направляет `/api/ai-tutor/` на cluster service, поэтому отдельный публичный NodePort или host-nginx route не нужен.

Возрастная политика AI-разговора определяется только backend по `student_profile.birth_date`: `<13 = CHILD`, `13–17 = TEEN`, `18+ = ADULT`; non-student роли получают `ADULT`. Параметра `agePolicy` в запросах каталога и создания сессии нет. Если у `STUDENT` дата рождения не заполнена, ожидаем `409 Conflict`; сначала сохраните дату рождения через профиль SPA/API. `ai-tutor-service` читает `app_user` и `student_profile` через JPA entity/repository и не содержит прямых SQL-вызовов.

Keep `org.hibernate.orm.connections.pooling` at `WARN` for this service: the shared dev JDBC URI can contain connection parameters and must not be printed by Hibernate's startup database-info logger.

Для профиля GPT-Live в DEV выберите `openai.enabled=true`, `openai.liveModel=gpt-live-1.1` и `openai.assessmentModel=gpt-6-luna`. Секрет `playsay-openai/api-key` доступен только серверу. До открытия тьютора требуются совместимые backend и web и применённые changesets AI Tutor. Пройдите под взрослой demo-учётной записью запрос микрофона, старт, разговор, оценку, штатное завершение и обрыв. Сопоставьте активные и ожидающие секунды, делегированные вызовы и результат server-side hangup. Запись разговора выключена (`store=false`). При откате установите `openai.enabled=false` и `openai.drainExistingSessions=true` одним GitOps-изменением. Новые диалоги закрыты, а у сервера остаётся ключ для hangup ранее созданных сессий, включая восстановление после перезапуска. Сверьте подтверждённые завершения и неизвестный расход. Снимите `drainExistingSessions` после завершения очистки.

Проверка после rollout:

```bash
kubectl -n playsay-dev rollout status deploy/ai-tutor-service
kubectl -n playsay-dev get svc ai-tutor-service
kubectl -n playsay-dev port-forward svc/ai-tutor-service 18087:80
curl -fsS http://127.0.0.1:18087/actuator/health
```

До допуска ученика проверьте доверенные сведения о возрасте, действующую запись допуска и ревизии согласованной школой политики удаления и проверки безопасности. Для детей младше применимого возрастного порога требуется подтверждённая настройка Zero Data Retention проекта для Live и делегированного API. Пустые ревизии условий должны закрывать соответствующий доступ. Не вносите фиктивные ревизии ради теста. [Условия OpenAI для несовершеннолетних](https://developers.openai.com/api/docs/guides/safety-checks/under-18-api-guidance)

Production-допуск детских голосовых сессий блокируется до документированного родительского согласия, сроков удаления аудио и safety-eval свободных тем. AI-тренер не выполняет pronunciation scoring: неразборчивую реплику нужно запросить повторно без сохранения `TURN_EVALUATION`.

## Individual Lesson Push-to-Talk Translation

Перевод в live classroom работает только для `INDIVIDUAL` lesson с одним teacher и одним student и выключен для каждого ученика по умолчанию. До smoke основной преподаватель, активный замещающий преподаватель или администратор должен явно включить галку голосового перевода в карточке ученика. Без галки у teacher и student отсутствуют кнопка, статусы, captions, disclosure и связанные pointer/keyboard actions; frontend не вызывает translation API. После профильного разрешения обе стороны всё равно отдельно включают функцию внутри урока. Browser listener создаёт второй WebRTC connection к OpenAI Realtime Translation; source LiveKit microphone track подключается к нему, пока remote participant удерживает push-to-talk, и отключается после capture tail до 300 мс. Переведённый звук и последние три caption существуют только в браузере, backend их не сохраняет.

`api-gateway` выдаёт короткоживущие client secrets через authenticated `POST /api/schedule/lessons/{lessonId}/translation-session`. Постоянный provider key должен оставаться в существующем Secret `playsay-openai`, key `api-key`; не выводите его через `kubectl get secret`, shell history или логи. Dev values включают:

```yaml
lessonTranslation:
  enabled: true
  provider: openai
  model: gpt-realtime-translate
  baseUrl: https://api.openai.com/v1
  existingSecret: playsay-openai
  apiKeyKey: api-key
```

Chart передаёт в `api-gateway` `PLAYSAY_LESSON_TRANSLATION_ENABLED`, `PLAYSAY_LESSON_TRANSLATION_PROVIDER`, `PLAYSAY_LESSON_TRANSLATION_MODEL`, `PLAYSAY_LESSON_TRANSLATION_BASE_URL` и secret-backed `PLAYSAY_LESSON_TRANSLATION_API_KEY`. Перед classroom smoke проверьте только наличие Secret и rollout, не значение ключа:

```bash
kubectl -n playsay-dev get secret playsay-openai
kubectl -n playsay-dev rollout status deploy/api-gateway
kubectl -n playsay-dev logs deploy/api-gateway --since=10m | rg 'Lesson translation credential request failed|Started ApiGatewayApplication'
```

Smoke выполняется двумя authenticated браузерами в одном начавшемся individual lesson:

1. Оставьте профильную галку выключенной и войдите teacher и student. У обоих не должно быть кнопки, статусов, captions, disclosure или клавиатурного управления переводом; в Network не должно быть запросов к `translation-session`.
2. Проверьте backend guard: запрос `POST /api/schedule/lessons/{lessonId}/translation-session` от участника урока возвращает `409` с `LESSON_TRANSLATION_PERMISSION_REQUIRED`, а в backend-логах нет попытки запроса credential provider.
3. Основной преподаватель, активный замещающий преподаватель или администратор включает галку в карточке ученика. Обновите страницу classroom либо войдите заново в обоих браузерах; открытый без обновления room token не обязан менять UI.
4. Teacher и student отдельно включают перевод внутри урока. Teacher удерживает кнопку и student слышит `app_user.locale` (`ru`, `de` или `fr`), затем student удерживает кнопку и teacher слышит английский. Во время translated output исходный голос должен быть приглушён, после реплики — восстановлен. После refresh captions должны исчезнуть.
5. Снимите профильную галку. UI уже открытого classroom может оставаться до refresh/повторного входа, но новая попытка получить credentials должна сразу вернуть `409`; после обновления элементы перевода снова полностью отсутствуют.

Group lesson, неподдерживаемый locale и участник вне lesson должны получать явный отказ без отправки аудио provider.

Если provider недоступен или нужно быстро отключить контур, установите `lessonTranslation.enabled=false` и синхронизируйте ArgoCD. Это отключает только credential endpoint/translation control и не мешает основному LiveKit classroom. Не заменяйте этот rollback остановкой Docker, LiveKit, Amnezia или root site на `play-and-say.ru`.

### Dev SFU source-port preservation toward Selectel

The isolated `ansible/playbooks/ax41-dev-sfu-nat.yaml` owns only `table ip honey_school_dev_sfu_nat` and its independent systemd unit. Priority 99 precedes libvirt MASQUERADE: exact dev VM source ports 51000–51049 toward Selectel retain their exact public source ports. It does not reconcile the shared production/dev DNAT unit, flush conntrack, reload nginx or restart any VM/SFU. The dev TURN egress allowlist must not be broadened to arbitrary AX41 ports.

Run syntax/check and review the rendered 50 exact mappings from a clean pushed infra revision. After confirming zero participants, apply this play only, repeat check, inspect the dedicated table and verify two-browser media plus the existing forbidden-destination probes. New mappings affect new conntrack flows; never flush shared connections to accelerate a test. The service survives reboot and libvirt rule refresh because its table is independent. Rollback requires disabling RF dev media for new sessions through GitOps, draining dev sessions, then removing this dev-only service/table through the corresponding reviewed configuration change; stopping its unit alone deliberately leaves existing NAT rules intact.

Dev LiveKit includes only VM uplink `enp1s0` for RTC candidates; CNI/Flannel candidates are excluded to avoid guest MASQUERADE port changes. This works together with the dev-only AX41 SNAT table. Inspect the actual uplink name after a VM rebuild before enabling RTC.

The RTC interface filter is emitted only when explicitly configured. The regional-routing feature candidate carries the same uplink-only filter for production after read-only confirmation of enp1s0; this candidate is not deployed under the production hold. Keep the production port/resource/batch-IO profile when promoting.

### Browser connection diagnostics

Select checks and reuse evidence according to [verification efficiency](verification-efficiency.md). Preserve failed runs and mandatory acceptance gates; repeat checks affected by changes, drift or new symptoms.

The web application exposes its local connection panel with Ctrl+Alt+Shift+D on Windows/Linux or Cmd+Option+Shift+D on macOS, and a diagnostics button. Escape or the same shortcut closes it. The physical D key is layout-independent; editable controls and composition/repeated key events are excluded. The panel separates expected topology from observed public endpoints and selected TURN relay evidence, expires observations after 15 seconds, and remains readable when telemetry intake fails. An endpoint response alone does not certify the internal network path. Use separate publisher/subscriber media evidence and received-media events when assessing a lesson. UI availability in a source candidate is not production delivery evidence. Dev delivery and the separate failed/successful long-run evidence are recorded in [RF dev connection diagnostics acceptance](../migrations/ax41/evidence/20260905-rf-dev-connection-diagnostics.md); retain both outcomes when assessing a production candidate.

Before promotion, run `python3 scripts/audit-rf-turn-parity.py --ssh-key /protected/key/path` from the reviewed infra revision. It checks actual dev/prod TURN options, intentionally distinct port ranges, independent nonempty REST secrets and certificate references, and emits booleans only. A passing configuration gate still requires browser allocations, received media and the production-specific network canary. It never changes either service.


### Isolated AX41 dev GeoIP delivery

Use `scripts/apply-ax41-geoip-dev.sh <full-clean-pushed-infra-commit> syntax|check|apply`. This play installs the local reader/updater and a shared classification map, but only inserts navigation hooks into the four existing dev web/key HTTP/HTTPS vhosts. It refuses an enabled production flag and preserves all other vhost bytes. Package installation suppresses automatic service starts/restarts; nginx receives only a validated graceful reload. The full edge role consumes the same separately managed policy file.

Initial download is explicit: run `systemctl start honey-school-geoip-update.service` on AX41 after the disabled-safe play. Check `mmdblookup` for country_code and asn on public IPv4/IPv6 fixtures, the protected state metrics and timer. Never print provider credentials. Daily activation is serialized and restores the previous database/configuration on validation or reload failure without advancing the success timestamp.

Enable or roll back dev entry by changing only `honey_school_geoip_redirect_dev_enabled` in Git and repeating the exact-ref play. The original dev-only play assumes production is disabled; after production activation, reconcile flags through the scoped production policy play below. Set `honey_school_geoip_updates_enabled: false` in Git and apply to pause the timer independently; preserve the last verified database and its age limit. Restore the validated last-good database with `/usr/local/sbin/honey-school-update-ipinfo-lite --rollback-last-good` after pausing the timer; its original success timestamp is restored, not renewed; never edit credentials to simulate provider failure.

### Scoped production GeoIP activation and rollback

Production browser redirects are enabled for honey.school, online.honey.school and key.honey.school; dev retains its independent enabled flag. Apply `scripts/apply-ax41-geoip-prod.sh <full-published-commit> syntax|check|apply` from a clean checkout whose current branch HEAD is published. This changes only the shared policy and six production HTTP/HTTPS root-location includes, validates nginx and performs a graceful reload. Existing database, updater, credentials, other vhosts and application VMs are not provisioned by this play. Failed validation/activation restores both previous files. Verify the actual MMDB age/country classification, flags, six includes, exclusion matrix and unchanged nginx master PID. Synthetic loopback tests prove policy, not a real RF last-mile browser session.

Rollback sets only `honey_school_geoip_redirect_prod_enabled: false` in Git and repeats the same exact-ref workflow. The existing dev provisioning play still refuses an enabled production flag; use this scoped policy play for flag reconciliation once production is active, and review separate provisioning changes before touching the shared host. Keep API, auth/callback, WebSocket, LiveKit, collaboration, ACME, ops and trusted Selectel-peer exclusions. Unknown/non-RU clients do not redirect and .ru never redirects back.

## Production classroom logs hotfix

**Status 2026-10-04: technically deployed as `release/01.007.11`; real RF classroom acceptance pending.** Production VictoriaLogs, three sanitized collectors and opt-in collaboration lifecycle output are running. [Delivery evidence](../migrations/ax41/evidence/20261004-release-01.007.11-production-logs.md) records the gates and remaining canary. The current production root and operational `current-release.txt` baseline are `.14` after the Text annotation release, preserving lesson-time .12 and HTML-game .13 fixes ([delivery evidence](../migrations/ax41/evidence/20261005-release-01.007.14-text-annotation.md)). This does not certify the pending real RF classroom/logging acceptance of `.11`. Preserve the current running digests and declarative configuration in subsequent candidates. Earlier release-status paragraphs are historical snapshots. Recheck live revision/digests and zero active lessons before authorized delivery. AX41 is the only active platform; the former VDSina was deleted and is never a logging fallback or rollback target.

### Local checks

From the infra checkout:

```sh
python3 -m unittest discover -s scripts/tests -p test_production_logs.py -v
# Use a Python with Jinja2/PyYAML (the existing Ansible runtime is sufficient):
/opt/homebrew/opt/ansible/libexec/bin/python -m unittest discover -s scripts/tests -p test_production_log_ingress.py -v
/opt/homebrew/opt/ansible/libexec/bin/python scripts/tests/production-log-pipeline-smoke.py
helm lint helm-charts/monitoring-lite -f helm-charts/monitoring-lite/values-prod.yaml
helm lint helm-charts/collaboration-service -f helm-charts/collaboration-service/values-prod.yaml
ANSIBLE_CONFIG=ansible/ansible.cfg ANSIBLE_ROLES_PATH=ansible/roles ansible-playbook --syntax-check -i /absolute/path/to/reviewed-collector-inventory.yaml ansible/playbooks/production-log-collectors.yaml
ANSIBLE_CONFIG=ansible/ansible.cfg ANSIBLE_ROLES_PATH=ansible/roles ansible-playbook --syntax-check -i /absolute/path/to/reviewed-ax41-inventory.yaml ansible/playbooks/production-log-ingress.yaml
```

The Docker smoke uses temporary synthetic credentials, an isolated network and localhost-only ports 18443/19428; it removes its containers/network afterwards. It does not contact production or dev. In platform `collaboration-service`, run `npm ci --ignore-scripts`, `npm test`, `npm run build`, and fresh dependency scans. Full Node audit findings are separate from the JVM accepted-risk policy; do not call an omit-dev scan full dependency clearance.

### Authorized delivery only

1. Publish/review the scoped semantic changes in **both** platform and infra develop. Confirm remote ancestry/source-to-result SHA mapping using the established release contract. Validate collaboration on dev with the enabled logging flag and production-equivalent collector fixtures in isolated acceptance inputs; preserve current dev Fluent Bit credentials/output. Require successful security gates and retained raw reports before publication.
2. Resolve the next unused fixed-width numeric hotfix from the **current production baseline**, not stale local develop. Rebuild only collaboration-service. Review desired-state differences and preserve all other product digests, image build metadata and production routing. Normal application pre-release backup, migration gate (no new schema migrations here), ready-candidate validation and Jenkins procedures still apply.
3. Generate dedicated credentials once with `python3 scripts/prepare-production-log-secrets.py --directory /absolute/private/operator/directory`, then deliver only `production-log-secrets.yaml` with `production_logs_local_secrets_dir` pointing there from a clean pushed numeric release. The role preserves existing shared directories/verifiers and requires nginx worker read access. Provision distinct collector usernames/passwords in AX41 `/etc/honeyschool/secrets/production-log-ingest.htpasswd` (root:www-data, `0640`). Dev users must not appear in it. On each of Selectel, physical AX41 and production guest provision root-only `0600` curl files `/etc/honeyschool/secrets/production-logs.curl` and `production-log-metrics.curl`. Do not print values, use shell argument passwords or copy dev credentials. The ingestion config has URL `https://ops.honey.school/victoria-logs/insert/jsonline`; metrics uses `https://ops.honey.school/production-log-metrics`. Resolve `ops.honey.school:443` to `65.109.55.110` on RF/prod guest and `127.0.0.1` on physical AX41, preserving the hostname for verified TLS. No `insecure` or redirect option. Verify route-local peer address, credential isolation, TLS and rejection tests before enabling collectors.
4. In the approved zero-active-lesson window, GitOps-sync the production storage chart first and confirm readiness/PVC/private NodePort; then deliver only the new ingress include with `production-log-ingress.yaml` and explicit `production_logs_ingress_enabled=true` using the AX41 inventory. The scoped role preserves current virtual hosts, performs `nginx -t`, gracefully reloads on changes and restores original config/snippet on activation failure. **Do not run broad ax41-host/rf-edge/guest bootstrap plays to deliver this hotfix.** Ansible check-mode reads current config; remote check-mode itself requires operational authorization.
5. Prepare a private combined inventory from `ansible/inventories/production-log-collectors.yaml.example`, restricted to RF `94.102.89.213`, physical AX41 `65.109.55.110`, guest `10.60.0.20`. Set the declared profile per host and enable only after protected transport succeeds. Deliver `production-log-collectors.yaml` with explicit `production_logs_enabled=true`; credentials are prerequisites, not generated by the role. Unit actions affect only `honey-production-logs.service`. Repeat both scoped plays and require `changed=0` on the second pass.
6. Confirm ArgoCD Synced/Healthy, unchanged dev ingestion, every source's heartbeat/input status, real input-path fixtures, original UTC/+03 timestamps, queued retry recovery, no unexpected drops/suppression and p95 `quantile_over_time(0.95, honey_prod_logs_delivery_lag_seconds[15m]) <= 30` during normal delivery after initial backlog drain. This is source-to-HTTP-ack lag, not a server-assigned receive timestamp. Observe resource use against 64Mi state/128Mi memory/10% CPU per collector, shared RF headroom, 10Gi storage request and disk pressure thresholds. A healthy pod with empty logs is not acceptance.
7. Run the existing approved two-participant RF production canary and shared-host acceptance window. Exercise real signaling, TURN allocation, RTC lifecycle, existing route diagnostic and collaboration connections without artificially breaking lessons. Preserve sanitized evidence, actual module/source/result SHAs and digests. Update production release pointer only after the existing gates pass. Do not archive until the semantic fix is verified on published develop in both repositories.

### Exact incident interval

Use the VPN-protected operator route with a private curl transport config (DNS/resolve/CA settings as required; no public product token):

```sh
python3 scripts/query-production-log-window.py \
  --start '2026-10-04T09:48:30+03:00' --end '2026-10-04T09:50:00+03:00' \
  --curl-config /absolute/path/to/private-operator.curl
```

The report prints only aggregate counts/coverage and shared opaque signaling-pair counts; it deduplicates retries by event_id. Maximum window is two hours and result limit 10,000 (truncation is explicit). Inspect `missing_telemetry`/`input_unavailable` before treating zero events as silence. Align the same UTC interval with existing path/media/NIC/clock evidence. TCP/HTTPS success does not establish UDP media availability or a specific failing provider/hop. This new pipeline cannot reconstruct absent historical production events.

### Independent rollback

Disable `production_logs_enabled` and run only the collector play. Leave its sanitized queue intact. To revoke ingestion/query routes, run the scoped ingress play with explicit `production_logs_ingress_enabled=false` to render a deny-only snippet and gracefully reload after `nginx -t`; reconcile the same production route flag in Git desired state; retain dedicated verifier files for controlled recovery. Do not remove broad product routes or apply broad host config. Disable VictoriaLogs through the numeric GitOps desired state only after collectors stop; PVC has `Prune=false` and `helm.sh/resource-policy=keep` and must not be deleted. Keep dev logs/metrics independent.

Disable new collaboration output with `collaboration.connectionDiagnostics.enabled=false` through its GitOps release. This flag/image change causes a normal collaboration rollout; schedule it in a zero-lesson window rather than claiming it needs no restart. Storage/collector rollback can proceed independently while leaving the running collaboration image alone. Never restart coturn, LiveKit, API or nginx for logging rollback, and never use the deleted legacy contour.

Production log missing-source timing must be observed live: launch polling before the scoped RF collector stop, allow at least four minutes for the whole observer (including Ansible setup), record first firing relative to the last received source heartbeat, and recover the RF collector immediately afterwards. The dedicated production log rule group overrides only its own `eval_delay` and `latency_offset` to one second (the backend rejects zero). Default 30-second evaluation/query delays are not included in the nominal 105-second bound and would invalidate that claim.

## Server-authoritative lesson time and extension rollout

This procedure applies to the `hotfix-server-lesson-time-and-extension` implementation after separate delivery authorization. The scoped production delivery status is recorded below.

1. Refresh actual runtime and numeric release pointers. Validate the additive API migration `2026-10-04-001-lesson-access-extension.xml` against existing rows: zero extension seconds, zero initial revision, unchanged scheduled start/end. Use the approved migration job/review process; do not run an ad-hoc production SQL migration.
2. Accept on DEV with authenticated teacher/student clients. Shift browser wall clocks by ±10 minutes, change them mid-lesson and restore a sleeping tab. Check initial cutoff = scheduled end +10 minutes, teacher offer at cutoff -2 minutes, two repeat extensions, concurrent teacher tabs, missed realtime update, uncertain response and student rejoin after the original cutoff.
3. Publish the reviewed numeric hotfix through GitOps with API before web. Confirm actual loaded frontend asset/build revision and reload older classroom clients before relying on extension acceptance. API/web delivery does not require restarting LiveKit or coturn.
4. Verify both production online origins, teacher permission, student inability to extend, new deadline propagation, unchanged planned times and cutoff denial. Record deployment health, authenticated browser behavior and physical-device checks separately. Require semantic develop integration evidence for all affected repositories before closure.

Rollback preserves the additive columns and data. A previous backend ignores extension seconds and can shorten active extended lessons: drain those lessons or wait for their persisted effective deadlines before reverting the API. Inspect authorized deadline metadata without exposing participant identities, tokens or lesson content. Roll back declarative images/revisions using the current release runbook; do not drop columns or restart media services as a workaround.


### Lesson-time delivery status — 2026-10-04

Production baseline is `release/01.007.12`: reviewed ready infra `d7abfaf5ff2baf8b89d7917a3b7cd9e4bea2f9c7`, accepted platform `9124b4bff3c9d35ed6aa4924d70300ec4fa5cab1`. Only API/web changed after protected backups, the approved additive migration and all-seven schema convergence. All 19 applications were Synced/Healthy. Both online origins passed repeated +600-second extension and natural server cutoff, plus separate actual video rejoin after the old grace deadline with ±10-minute clocks. [Delivery evidence](../migrations/ax41/evidence/20261004-release-01.007.12-lesson-time.md) records exact digests, timestamps and limits.

The regional TURN credential guard still depends on Date.now; a +20-minute student clock prevented .ru media recovery in the stress run while server access remained valid. This release fixes lesson-policy time, not global authentication/media-clock behavior. General DEV shared image-focus smoke failures and real RF/physical/45-minute media-log acceptance remain separate. Do not infer those gates from Synced/Healthy or the scoped cutoff PASS.

Production hotfix `release/01.007.13` on 2026-10-05 adds explicit shared HTML-game termination for teacher and learner while preserving local minimize/reopen. Source `762402828eb45c826c09383b3b2cbe4c7635dbb2`, ready infra `c37aca059fe85a5f3e0f4e7a28795b94b69f3b78`; all 19 apps reached `Synced/Healthy`, and focused two-actor acceptance passed on both production origins after protected backup, seven-workload schema convergence and zero-activity checks. Exact-source DEV acceptance used an isolated immutable web357 frontend against real DEV collaboration50 because a parallel web rollout replaced the candidate. At .13 acceptance the production pointer was `.13`; preserve DEV values during merge-back. The earlier .14 candidate based on .12 was superseded by merging .13 into both .14 release branches and rebuilding against the actual .13 baseline. Evidence, backup checksums, acceptance limits and rollback: [release .13 HTML-game stop](../migrations/ax41/evidence/20261005-release-01.007.13-html-game-stop.md).

## Text annotation production release 01.007.14

Production and current-release pointer are `.14` after authorized promotion and authenticated Text acceptance on 2026-10-05. All nineteen apps are Synced/Healthy at ready infra `8de933f7818685d1b5e21c1a59b1b8da8f4b1739`; only web was rebuilt relative to .13. The production source `d7090c2b731e970869f865ae07ae264b0af5ebe0` preserves .13 and the Text patch. Seven-workload schema convergence and zero-activity checks passed before native ArgoCD promotion. Risk acceptance expires at the existing date; no new exception was introduced. [Gates, acceptance limits and rollback](../migrations/ax41/evidence/20261005-release-01.007.14-text-annotation.md).

## Classroom collaboration recovery hotfix

`COLLABORATION_RECOVERY_PROBES_ENABLED` is rendered by `collaboration.recoveryProbesEnabled`, defaults false and is enabled only on DEV until candidate acceptance and separate production authority. The capability is negotiated only on the Yjs channel; existing game/external-activity framing and heartbeat limits stay unchanged. Document-invalid and unsaved outcomes use bounded protocol close codes and sanitized `snapshot_outcome` logs. Retain the collector allowlist before promoting the new event taxonomy.

Before any collaboration image/config rollout or rollback, stop new test activity, allow pending snapshot saves to drain and require `playsay_collaboration_snapshot_queue_size` to reach zero for two successive polls. An unsaved terminal queue must not be cleared by restarting the service; reconnect the same authorized document to resume saving or investigate the bounded failure before scheduling a rollout. Process loss before acknowledgment remains outside this in-memory hotfix guarantee.

Accept two browsers on direct and RF DEV origins: missing/replaced documents, transient save failure with idle eviction, edits during in-flight save, sleeping/online transitions, OPEN half-open socket and stuck CONNECTING state. Verify convergence, API acknowledgment and saved-state restoration into a new runtime. Negotiated foreground recovery/error must complete within thirty seconds; normal drawing p95 <300 ms and every measured propagation <1 s. Preserve media continuity, identities and routing. Use fault injection only on synthetic DEV sessions; never deliberately break production lessons.

Build the next unused numeric candidate from the current production baseline and preserve all unrelated images/routes. A build-only request does not authorize root promotion, production collector apply or production capability activation. Merge durable hotfix changes and the completed release ancestry into develop of both affected repositories, preserving DEV values and keeping the live current-release pointer unchanged until separately authorized promotion. Verify ancestry or reviewed source-to-result equivalence with the standard release contract. Capability rollback uses the declared false flag and the same drained zero-lesson rollout procedure; no coturn/LiveKit restart, PVC deletion or database restoration is part of it.

Build-only candidate `release/01.007.15` is ready after dispatcher #94; exact source/digests, develop integration, DEV acceptance and the separate Text smoke limitation are in [build evidence](../migrations/ax41/evidence/20261006-release-01.007.15-collaboration-recovery-build.md). This does not authorize production promotion; the live pointer remains `.14`.

## Production collaboration recovery release 01.007.15

Owner-authorized `.15` is active at infra `b9a48693ed660626c6be7d39c4fda728d564af52` with negotiated recovery enabled and all nineteen apps Synced/Healthy. Seven schema gates required no migration; four protected backups pass checksum/archive checks. Direct/RF authorized snapshot/probe/browser-restore acceptance passes, with p95 170/147 ms. Fixture accounts are removed and the production pointer advances to `.15`. [Production evidence and acceptance limits](../migrations/ax41/evidence/20261006-release-01.007.15-collaboration-recovery-production.md) retain exact source/digests, collector deployment, merge-back and rollback.

## Session recovery production release 01.007.16

Owner-authorized `release/01.007.16` runs at ready infra `5c4bca75c75d64e145388b981d26ad2a667940c2` with platform source `b3da7da314702765d04a5616233a29f6e696be09`. Only the web runtime image changed. All nineteen applications are Synced/Healthy; normal public-origin registration, reset, recovery and two-participant classroom acceptance passes on both domains. The accepted production pointer advances after those checks. [Release evidence and limits](../migrations/ax41/evidence/20261009-release-01.007.16-session-recovery.md) records backups, schema convergence, security acceptance, source scope, release-head merge-back and rollback to `.15`.


### Lesson Text collaboration release 01.007.17 build

The owner-authorized build-only Text hotfix candidate is ready at infra daafb47a02ec448188566f95988a0de494f29e55, platform 4297273f1639a23e08cb91a5639e810db3acc3bb. Only web-app is rebuilt; all other production values remain the release/01.007.16 baseline. Both DEV origins passed authenticated teacher/student concurrent input/gesture, keyboard focus, delayed handoff, API snapshot and fresh-entry acceptance. The owner applied the exact frontend build-tool exception through its unchanged expiry and deferred the REST expected-material guard. [Build, integration and acceptance evidence](../migrations/ax41/evidence/20261009-release-01.007.17-text-collaboration-build.md) records scope, hashes, CI and cleanup.

At the 2026-10-09 build-only handoff, the production pointer and live applications remained release/01.007.16. Before separately authorized promotion, refresh zero-activity/drain, protected backup and mandatory all-workload schema convergence, revalidate the ready platform/infra HEADs and digests, and perform native GitOps and both-origin production acceptance. Reload existing classroom clients to obtain the new Text behavior. Preserve DEV values and the production pointer when integrating completed release ancestry. The version helper referenced above was removed from current platform source; this preparation used its reviewed pre-deletion Git-history implementation for numbering and verified the remote number was unused.


### Lesson Text collaboration production release 01.007.17

Owner-authorized release/01.007.17 is active at ready infra daafb47a02ec448188566f95988a0de494f29e55, platform source 4297273f1639a23e08cb91a5639e810db3acc3bb. Only web-app changed. Fresh four-database backups, seven schema-convergence gates without migration and the exact existing frontend security exception passed. The owner identified the sole schedule window as a test; actual participants/rooms/connections and snapshot queue were zero at promotion. All nineteen apps are Synced/Healthy and both public origins passed 28 authenticated teacher/student Text checks each. Own fixtures/accounts are cleaned and absence verified; production pointer advances to .17 after acceptance. [Production gates, source, acceptance limits, cleanup and rollback](../migrations/ax41/evidence/20261011-release-01.007.17-text-collaboration-production.md) retain evidence. Existing classroom pages need reload for the new frontend.


### Student planned-lesson visibility production hotfix — 2026-10-12

Owner-authorized release/01.007.18 is active at ready infra 3890b103d6026b6dacb8bad176ee1469e254dc0b, platform cdabe471ba2810ff468df65217911430fb6e912a. Student schedule cleanup now preserves assigned planned lessons independently of join availability. Only web-app changed, after refreshed four-database backups, all-seven schema convergence without migration, exact accepted frontend risk and zero-activity/window checks. All nineteen applications are Synced/Healthy; both public origins pass 12/12 authenticated schedule checks each. Own fixtures/accounts are removed and absence verified. Production pointer advances after acceptance; merge-back retains current DEV values. Existing browser pages require one reload. [Exact source, digests, gates, canary limits, cleanup, integration and rollback to .17](../migrations/ax41/evidence/20261012-release-01.007.18-student-schedule-visibility.md).

### Near-term scheduling and Keycloak upgrade candidate — 2026-10-14

The owner authorized the current near-term scheduling hotfix and Keycloak upgrade for DEV and PROD. At this review, live production/current-release remains `release/01.007.18` and the existing `.19` candidate is incomplete (`building`); refresh both pointers and source heads before resuming. Published DEV web391 contains the scheduling correction; API203 passed the renewed Kotlin gates and rollout. Keycloak15 failed the expired Netty acceptance on the previous 26.7.3 source. These are separate results, not final combined DEV acceptance.

The locally tested 26.8.1 candidate pins upstream digest `sha256:79c623a22abacf3fe6c00a5fb30f5b7843d717b234033b80995891c06116d244` and aligns the lesson provider SPI dependencies. Native CI/DEV startup with the declared `900Mi` memory limit is still required. Keep issuer, realm, browser-flow/theme semantics, credentials, PostgreSQL engine and PVC unchanged; do not repair/reconfigure the realm merely because the server image is upgraded. Local amd64-emulated migration/restore at 1100 MiB does not establish native capacity or real registration-service acceptance.

Before publication, resolve the Netty 4.1.139 vendor security-fix discrepancy. Official Keycloak 26.8.1 contains Netty 4.1.138; the old CVE-2026-62380 is fixed, but its expired exception does not cover additional upstream findings. Do not automatically add a waiver, alter only provider compile dependencies or replace a runtime JAR without coordinated compatibility/security verification. Platform evidence and remaining gates: `docs/security/keycloak-upgrade-2026-10-14.md`. Existing frontend/Kotlin package matrices and deadlines remain unchanged; delivery permission is not new risk acceptance.

Once final dependencies and source are verified, integrate into published develop, run the required affected-target CI and fresh full audits/scans, then verify exact-source DEV current-minute/+10-minute creation and teacher/student list visibility after reload/reconnect. Also require the disposable registration/email/confirmation/login/reset/old-password-rejection journey, virtual Passkey regression, real provider redemption, current-session/credential metadata, theme layouts, native startup/probes/resources and migration/restart/backup restore evidence.

Resume the numeric candidate only from this accepted DEV SHA; retain all affected targets from the incomplete attempt and include Keycloak. Before promotion, refresh protected four-database backups, verify Keycloak pre-upgrade restore, all enabled application schema-convergence workloads and zero active lessons/participants/rooms/connections/snapshot queues. Promote through the numeric ArgoCD release, inspect affected startup logs and immutable image/source metadata, run both-origin authenticated acceptance and clean synthetic fixtures before advancing current-release. Merge both final release heads into remote develop, preserving current DEV values. Keycloak schema rollback requires the verified pre-upgrade database backup and is not achieved by reverting only its image.

The owner subsequently selected the coordinated Keycloak/Netty 4.1.139 rebuild on 2026-10-14. The initial local Linux amd64 image passes packaged metadata, upstream non-Netty equivalence and 16 PostgreSQL 17/auth/session/restore checks at 900 MiB under emulation. Expanded server/build-tool security scanning exposes additional findings beyond the former SPI-only closure. Platform source also stages compatible aircompressor/Plexus/MySQL fixes and an independently proven exact Quarkus/MariaDB wrong-product rule. Docker transport's shaded HTTP CVEs remain unresolved; the subsequent owner runtime-scope instruction below permits them only with proven absence from the running server. Local storage I/O invalidated the remediation retry, so require a fresh successful native CI result and final image/runtime inventory before any DEV or PROD rollout. Preserve the tested initial candidate separately from the unverified additional remediation.

Reconcile numeric .19 scope before resuming: current develop has 87 product-source differences from .18 outside the requested fix. Use the current accepted-DEV ancestry contract with an explicitly reviewed fix-only source tree; do not infer promotion authority for adjacent features. Release/develop merge-back must preserve ongoing develop work while proving the completed hotfix/release ancestry.

On 2026-10-14 the owner instructed that components proven absent from server runtime do not block DEV/PROD publication; the policy is recorded in root/platform AGENTS.md. Keep all configurations/tools in fresh scans and archive raw reports plus `gate.json.outsideRuntime`. For the current Keycloak candidate, verify exact Docker transport/child metadata hashes occur only in `serverAugmentation`, inspect the build-enforced server-main SHA-256 inventory, and confirm the image-coupled `start --optimized` entrypoint prevents startup augmentation. Deployment-only libraries can remain in the image; do not claim entire-image absence. Missing evidence, changed runtime membership, unmatched findings and scan errors still block. This is separate from a vulnerability fix, a false positive or expiry renewal. See platform `docs/security/keycloak-upgrade-2026-10-14.md#outside-server-runtime`. Jenkins16 verified the other staged remediation at source 20412ed3; the new runtime-scope/image candidate needs its own fresh native scan and acceptance.

During native near-term/Keycloak acceptance on 2026-10-14, DEV email-service at 320 MiB was OOMKilled while registration called it, causing HTTP 503 (`InternalHttpTransportFailure`). DNS, ClusterIP and ready endpoints were verified; after restart the service health path returned 200. Set DEV's memory limit to 512 MiB with fixed 96/192 MiB initial/max heap, matching the existing PROD heap/limit envelope, through GitOps. Recheck zero new restarts and the actual registration/email/reset journey before accepting the candidate; unrelated image/source metadata and PROD resource values remain unchanged.

The closed OWASP dependency-security snapshot refreshed on 2026-10-14 has `odc.mv.db` SHA-256 `fa1befec1438386afb27750c686a42cd1d5fd21412cd19064d30ef66e93ff2c0` (253812736 bytes). It was installed atomically into eleven configured CI seed directories after verifying no open database handles; earlier seed directories remain recoverable. The per-build fresh advisory update remains mandatory. This reduces repeated old-seed downloads and does not establish security clearance.

Jenkins20 built the native Keycloak image at `79e89e1fb7b4d6f0d6cc935a46f43a6797fad6ab`, passed fresh security/provider tests and published DEV digest `sha256:7b42c32d13687492437a91c4616381fdebdd113a6cdcd10fc79a6fd7f9998927`. The new exact-digest rollout check exposed the previous CI account's missing read permission in namespace `keycloak`; retain CI20 as failed, not successful. The GitOps remote-deployer overlay grants only get for StatefulSet `keycloak` and get/list/watch for pod readiness in that namespace. No Secret, exec, workload write or production access is granted. Re-run the exact gate under `system:serviceaccount:playsay-ci-access:playsay-ci-deployer` and verify positive reads plus denied Secret/workload-write permissions before native acceptance; release module CI and finalization remain required.

On 2026-10-14 at 19:23 MSK, the owner requested that near-term/Keycloak production promotion wait until the current lesson ends. Live schedule shows an IN_PROGRESS lesson at 19:00–20:00 MSK, with its unified access deadline at 20:10 MSK. This is a scheduled end, not proof of drained runtime; recheck extensions, all open lesson windows and two zero activity snapshots immediately before promotion. Do not interrupt or force-complete lessons. A thread heartbeat checks every ten minutes, performs preparation before 20:10, and may promote only the ready numeric candidate after all gates and the hold clear; pause it after confirmed delivery/merge-back.

Platform Keycloak PR59 was merged into remote develop as `eed588a90ba65f67944724e964e727c0262644ff`; the scheduling fix was already present through PR57. Infra develop contains the runtime-scope policy/runbook, email DEV resource remediation and least-privilege rollout reader. Seven exact-source PROD schema status workloads for platform `87a9389c41afba98757ca3375399c7dd1963aced` completed with zero pending changesets. Release110/final candidate readiness and both final release-head merge-backs must still be checked live. Existing backup/restore evidence is protected under `/var/backups/playsay/release-01.007.19-20261014T151250Z`; refresh it near promotion.

Release110 completed all fourteen exact-source module jobs for platform `87a9389c41afba98757ca3375399c7dd1963aced`; numeric infra candidate is ready at `7c70b39b3a548c73db5112f1d367cf0be934bb73`, retaining accepted DEV `79e89e1fb7b4d6f0d6cc935a46f43a6797fad6ab`. Independent review verifies nineteen production Application revisions, unchanged production config apart from fourteen image/build records, and the reviewed thirty-path source scope. Production still remains on .18 while the owner's lesson-time hold applies. Refresh remote refs/readiness and activity before promotion.

The exact release security index contains twenty JVM gate records with zero blockers, including five retained outside-runtime matches in Keycloak. Web393 archives only its browser extension, so do not claim that its artifact is an audit report. A supplemental CI-host full frontend audit used an immutable Git archive of the exact numeric source and verified lockfile SHA-256 `f3ae0afa5a29c7f804a03cbc2629c47307324da38d858a8312ba708b0cbf4f0a`. It runs the cached official Node22 client with production and development dependencies included and lifecycle scripts disabled; no dependencies/source were changed. Raw report is retained at `/var/tmp/playsay-nearterm-node-audit-20261014.1jX1QT/npm-audit-full.json` on CI and in the task reports. Six existing exact frontend advisory/package nodes remain accepted through the unchanged 2026-12-05 expiry; no other findings occur. Gate is passed-with-accepted-risks. The temporary mounted Node client and source/cache scratch were removed without pruning cached images.


### Near-term scheduling and Keycloak production release 01.007.19

Owner-authorized .19 is active at immutable ready infra `7c70b39b3a548c73db5112f1d367cf0be934bb73`, platform `87a9389c41afba98757ca3375399c7dd1963aced`. Promotion waited for 20:10 MSK and two fresh zero drain/window snapshots. Four protected backups, an actual isolated Keycloak restore, seven zero-pending schema gates and exact-source full security passed. All nineteen apps are Synced/Healthy and thirteen active affected digests match with zero new restarts. Actual Keycloak26.8.1/Netty4.1.139 preserves credentials, refresh sessions and virtual Passkey. Both public origins pass scheduling6/6, provider3/3 and registration/reset15/15 each. Own lessons/identities are cleaned; profile settings reset through the supported API. Current-release advances after acceptance; merge-back preserves ongoing develop work and current DEV values. [Evidence, retained initial .ru timeout, cleanup boundary and rollback](../migrations/ax41/evidence/20261014-release-01.007.19-near-term-keycloak.md).

### Shared HTML-game library DEV delivery — 2026-10-16

Owner authorized both develop merges and DEV rollout. Initial infra PR34 preserves current image metadata and leaves migration disabled. For the shared AX41 host use only `ansible/playbooks/ax41-dev-html-game-library.yaml` with the established AX41 inventory: check/diff first, then apply. It extends only the existing dev.online.honey.school upload expression and validates nginx before reload with backup recovery. It does not render production virtual hosts. RF DEV ingress uses the existing `rf-edge-dev.yaml --tags rf-dev-ingress` play, which renders only the separate development file. Test scoping using `python3 scripts/test-dev-game-library-routes.py`. Production origin configuration and promotion remain outside this authority.

Migration drain applies the authoritative lesson access deadline, including grace/extension; unknown deadlines fail closed, expired historical status rows stay unchanged. Actual runtime connections and processing must still drain. DEV database backup/isolated PostgreSQL restore preserved 275 legacy assets at `/var/backups/playsay/shared-html-games-20261016T140400Z`. No real-data backfill is implied by that restore.

DEV inventory/resume completed on 2026-10-16: `dev-inventory-1016-b` reports 275 READY/zero blocked; `dev-cutover-1016-b` completed at 16:37:30 UTC with 275 mapped, zero candidates, 241 verified material references and zero unresolved/blocked outcomes. The alias/checkpoint/source objects remain retained. Twenty verified copies share original games, yielding 255 active catalog entries. Admission and writes were restored through separate GitOps merges only after full reconciliation; the migration Job is disabled. Production migration remains unauthorized.

Before the successful resume, database backup `/var/backups/playsay/shared-html-games-20261016T162909Z` was restored into isolated PostgreSQL (275 legacy sources), dump SHA256 `b0e65c8227fe6acf9912f0a9e84650b1d80060eaad03e0190dd3db0c479edc58`. Private object backup `/var/backups/playsay/game-library-objects-20261016T162909Z` contains 1,502 objects / 668,021,781 bytes, every restored hash matched; manifest SHA256 `ee0d2ec944edc35275bd90f72796683f9f66d9e0e17017eb7eec3796bd6d4fe2`. Fresh drain snapshots at 16:30:32/16:32:50 UTC were zero. Earlier failed partial Job transactions were preserved and resumed; historical expired lessons were not force-completed.

DEV delivery on 2026-10-16 exposed retained terminal snapshots for stopped library games; the collaboration retirement correction recognizes only exact retired-game codes on signed LESSON_GAME claims. An agent V8 Inspector probe caused two DEV process exits and loss of eleven unpersisted queue entries before that correction was deployed. This is not graceful drain evidence. Do not evaluate unverified Inspector snippets against a service holding pending state: diagnostic JavaScript exceptions can terminate Node. Preserve raw incident evidence and use reviewed service instrumentation for pending-state diagnostics. [Delivery and incident record](../migrations/ax41/evidence/20261016-shared-html-game-library-dev.md).

Final DEV acceptance after the retired-snapshot correction: native primary14/14 and RF19/19 (five extra launch cycles), both-origin 20MiB upload boundaries, supported fixture cleanup and two final zero runtime/queue snapshots pass. All affected immutable imageIDs are ready and Argo Synced/Healthy. Native CI268 / collaboration60 and CI267 / web401 are SUCCESS; migration is disabled, writers enabled, maintenance disabled. The earlier diagnostic incident and unrecovered eleven pending payloads remain recorded separately; no lossless drain or production acceptance is inferred. OpenSpec9.1 completes; production/backfill/archive remain pending. [Complete evidence and source/digest table](../migrations/ax41/evidence/20261016-shared-html-game-library-dev.md).


## Lesson whiteboard candidate: enablement and recovery

DEV enablement completed on 2026-11-05 with the scoped admission fence, validated backup and exact scanned API image. Admission is reopened; authenticated SHARED and PARALLEL board checks passed on both DEV origins. Read [activation evidence](../migrations/ax41/evidence/20261105-dev-whiteboard-acceptance.md) for the verified coverage, remaining acceptance limits and rollback safeguards. Production is unchanged.

The DEV desired state enables the lesson whiteboard through `whiteboard.enabled`, rendered as `PLAYSAY_WHITEBOARD_ENABLED`. The chart default and production desired state remain `false`. Enabling the flag is not by itself evidence of successful authenticated classroom acceptance. Existing snapshots/material categories remain readable when the feature is off. Ordinary material category filtering does not grant board access.

On 2026-10-17 the owner authorized merging the whiteboard change into both develop branches and following native CI. That instruction permitted the normal DEV build path and kept the board flag disabled at the time. The subsequent DEV-only enablement does not authorize production promotion. Preserve the current shared-game library configuration and its completed migration state while extending collaboration binding constraints additively. Native dispatcher #269 and API211/vocabulary76/web402/collaboration61/keyboard111 all succeeded for source `54866462e405`. All 21 DEV applications converged Synced/Healthy with the three whiteboard changesets applied and the flag false. GitHub-to-Argo HTTP 502 required the documented API Application hard refresh; the callback fault itself is unresolved. See `docs/migrations/ax41/evidence/2026-10-17-lesson-whiteboard-develop.md` for immutable images, backup/security and credential-rotation evidence.

The owner requires release outside lessons. Before a separately authorized rollout, use the current AX41 zero-participant/room/connection and snapshot-queue drain gates, fresh security evidence, protected restorable backup and exact all-workload Liquibase convergence. Review the additive `2026-10-16-001-lesson-whiteboards.xml` migration and its conservative category backfill. Do not run manual database updates. Keep the flag off until compatible gateway, collaboration-service and web-app are deployed through GitOps; verify refreshed teacher/student pages before the next lesson, then enable only via the reviewed environment values. No dedicated legacy-tab blocking flow is added. Missing board capability on a new client must remain an explicit reload state without drawing.

The category backfill is PostgreSQL SQL inside the additive Liquibase changelog; it must remain executable by the existing standalone Liquibase Job without loading gateway application classes. Local disposable PostgreSQL 17 checks cover migration from the previous schema, malformed provenance and repeated execution preserving manual category choices. This does not satisfy the deployed contour's protected backup/schema-convergence gate.

Accept SHARED and three-client PARALLEL on direct/RF origins: lesson without material, teacher-controlled learner ink and immediate mutation revoke, foreign IDs/raw updates, background and camera follow, independent local expand, material roundtrip, clear epoch and delayed old save, reconnect/late join, completion/history and library categories. Local synthetic browser, H2 and disposable PostgreSQL tests do not replace real authentication/media, RF routing, physical stylus or server load acceptance.

For whiteboards, `Saved` requires a durable state vector and canonical delete-set acknowledgement for the current document/epoch. Closing a board socket requests draining accepted snapshots; trusted queued writes may complete after lesson completion, while new client writes/tokens are denied. A clear rotates the underlying document ID while retaining the board ID: an old snapshot's 404 is terminal for that cleared generation and must not recreate it. A passive board session rechecks authorization at most every five seconds; each mutation rechecks current authority before apply. Existing snapshot size, queue budgets, retry/deadline and no-payload logging policies remain authoritative.

If persistence fails, preserve the process and bounded pending queue, investigate sanitized `snapshot_outcome`/queue metrics and reconnect the same authorized document when allowed. Do not promise history contains unsaved edits or restart a terminal queue away. Retain the last durable history snapshot while investigating; process loss before acknowledgement remains outside the guarantee. Reuse the existing two-successive-zero-polls drain requirement before any image/config change.

Rollback disables `whiteboard.enabled` through GitOps outside lessons and returns new sessions to material presentation. Preserve additive tables, snapshots, provenance and manual category choices. Use a compatible reader for saved boards; do not drop columns/tables, recreate deleted generations, restart LiveKit/coturn or restore a database as an automatic UI rollback. Application delivery and develop integration still require their own authorization and evidence.

## Certificate renewal: AX41 and Selectel

The declared inventory is `helm-charts/monitoring-lite/files/certificate-inventory.json`.
It owns only active Honey School lineages: AX41 shared eight-SAN and root certificates;
Selectel root/www, production and DEV online/key/ops, and the independent production/DEV
TURN certificates. Other hosted services and deleted/archived resources are excluded.
Inventory is a desired-state list, not proof that its files, renewal configuration or
served chains currently exist. Before delivery reconcile every entry against the
actual host and active route map; an uncovered or missing lineage fails acceptance.
Keep AX41 keys on AX41 and Selectel keys on Selectel.

The shared RF template serves local HTTP-01 files first. Only the exact production
`ops.honey.school` and DEV `dev.ops.honey.school` opt into fixed AX41 HTTP fallback
for a missing local token. The raw token path must be one base64url segment and the
method GET/HEAD. Credentials, cookies, request bodies and forwarded headers are not
proxied. This HTTP-only challenge route continues working when origin TLS has
expired; application/auth upstreams retain verified TLS and the existing issuer.

### Local validation

Use an isolated infra checkout; do not copy the dirty primary checkout into a
candidate. Use a Python environment with Jinja2/PyYAML (the external Ansible runtime
already provides them). Docker tests use an isolated local nginx container and remove
only their own container/fixtures. No test calls Certbot or a production endpoint.

```sh
python3 -m unittest discover -s scripts/tests -p 'test_certificate_*.py' -v
python3 scripts/test-rf-edge-dev-contract.py
python3 scripts/test-rf-edge-media-relay-monitoring.py
python3 scripts/test-edge-log-collector-contract.py
helm lint helm-charts/monitoring-lite -f helm-charts/monitoring-lite/values-prod.yaml
python3 scripts/tests/check_certificate_alerts.py --promtool /absolute/path/to/external/promtool
scripts/apply-certificate-lifecycle-release.sh --syntax --owner ax41
```

### Scoped numeric-release delivery

The coding/apply workflow does not authorize publication or live operations. After
explicit delivery authority, refresh refs, select the next unused numeric infra
release, record exact SHAs, preserve running application image/digest and ArgoCD
pointers, and satisfy all applicable release/activity/schema/backup gates. A host-only
candidate changes ingress and certificate management; do not run the platform image
dispatcher or switch application ArgoCD revisions merely to repair a host certificate.
Retain protected backups/checksums of affected nginx files and Certbot metadata/keys
on their owning hosts. Never print keys, authenticated callback URLs or provider data.

Deliver and test DEV ingress first through its existing exact-commit wrapper. Apply
production ingress only with the new bounded option; it selects no media roles:

```sh
scripts/apply-rf-edge-dev-release.sh <accepted-40-character-infra-sha> ingress-check <ignored-rf-inventory>
scripts/apply-rf-edge-dev-release.sh <accepted-40-character-infra-sha> ingress-apply <ignored-rf-inventory>
scripts/apply-rf-edge-release.sh --check --acme-only --inventory <ignored-rf-inventory>
PLAYSAY_RF_EDGE_APPROVED_RELEASE=release/NN.NNN.NN \
  scripts/apply-rf-edge-release.sh --apply --acme-only --inventory <ignored-rf-inventory>
```

Review the whole template-render diff, not only ACME lines; unrelated differences
block apply. The production ACME-only owner uses a conservative candidate builder
that replaces only the known HTTP challenge block of `ops.honey.school` in the
existing file. It preserves every other byte and refuses an unknown block; it does
not reconcile accumulated full-template changes as part of certificate recovery. Validate nginx before graceful reload. The production scoped path requires
a pre-existing vhost file and restores its backup on validation/reload failure; DEV
keeps its separate rollback owner. Test local-only, origin-only, collision and absent
challenge files over public HTTP for both ops names, then remove only task-owned
probe files and prove their absence. Never place a real secret in a challenge fixture.

After staging validation succeeds, renew the existing AX41 shared lineage through the
reviewed issuance/renewal script, validate nginx and gracefully reload it. Retain all
eight SANs and the original lineage path. Compare disk and served fingerprints for
all names, using direct AX41 IP plus each SNI name for ops names routed publicly to
Selectel; separately validate public Selectel chains. A new file or timer alone is
not proof that nginx serves the new certificate. Do not roll back to an expired chain.

After initial TLS recovery, use the certificate-only playbook for each host owner:

```sh
scripts/apply-certificate-lifecycle-release.sh --check --owner ax41 --inventory <ignored-ax41-inventory>
PLAYSAY_CERTIFICATES_APPROVED_RELEASE=release/NN.NNN.NN \
  scripts/apply-certificate-lifecycle-release.sh --apply --owner ax41 --inventory <ignored-ax41-inventory>
scripts/apply-certificate-lifecycle-release.sh --check --owner selectel --inventory <ignored-rf-inventory>
PLAYSAY_CERTIFICATES_APPROVED_RELEASE=release/NN.NNN.NN \
  scripts/apply-certificate-lifecycle-release.sh --apply --owner selectel --inventory <ignored-rf-inventory>
```

This play touches only the inventory/runner and certificate systemd schedules; it
neither runs general infrastructure/media roles nor restarts an active media service.
It refuses unknown package/effective Certbot service arguments. Review any such
rejection before changing the wrapper; do not discard a custom operator workflow.
Reconcile non-package duplicate cron/timers during authorized preflight; never remove
unrelated service automation. Existing package Certbot cron is normally disabled by
its own systemd-host guard. No second production renewal timer is added: the existing
`certbot.timer` remains the owner. Its observer renews the same existing lineages by
name, continues after one failure and preserves processing of non-Honey-School
lineages without editing their configuration or exporting their metadata.

Deploy focused monitoring rules through reviewed GitOps, with unchanged application
images. For an infra-only certificate release, the production root may select the
numeric infra branch while every product child retains its accepted runtime branch;
only monitoring-lite selects the certificate release. Keep `current-release.txt` and
the application candidate manifest at the real platform baseline so subsequent
platform release tooling can resolve that platform source. Record the host overlay
separately; never manufacture a platform release or ready application manifest. The existing protected metrics import route/config on Selectel must already
exist; do not synthesize/reuse credentials. A missing exporter path is a failing
acceptance condition. AX41 uses the existing private VictoriaMetrics import path;
Selectel uses the existing protected config and direct AX41 TLS/SNI import route.

### Automatic checks and activation

| Owner | Schedule | Evidence |
|---|---|---|
| Existing `certbot.timer` | 00:00 and 12:00 host time, persistent | Per-lineage eligibility time/result, `not_due` versus actual renewal |
| `honey-school-certificate-health.timer` | Hourly at minute 05, persistent | Disk and actual served chain/name/expiry, fingerprint agreement |
| `honey-school-certificate-rehearse.timer` | Sunday 03:15 host time, persistent | Staging HTTP-01 rehearsal for every owned lineage |
| `honey-school-certificate-publish.timer` | Every five minutes | Existing monitoring receives state values with original observation times |

State is protected under `/var/lib/honeyschool/certificates`; inventory is under
`/etc/honeyschool/certificates/inventory.json`. Native renewal eligibility and locking
remain in force. Internal per-command random sleep is disabled because the existing
owner timer already schedules the bounded batch; preserve supported-client validation
during delivery. A lineage not yet due is a successful check; do not use forced
production renewal to demonstrate a schedule. Weekly staging runs suppress directory
and configured pre/post/deploy activation hooks and never replace production material.
Validate installed-version support during delivery. Failed commands expose only safe
stage/outcome metadata, never raw provider output. Test hooks separately against valid
production material in an approved rehearsal/harness.

Health probes use normal trust validation and protocol-appropriate TLS, not an HTTP
200 requirement; ops/VPN/TURN restrictions do not justify skipping TLS checks. Origin
probes do not follow public DNS to Selectel. Generic availability probes with skipped
verification cannot substitute for these checks.

nginx activation uses the existing validated graceful reload hooks. After a real renewal,
the observer checks the served fingerprint and validates/gracefully reloads nginx only
if the hooks have not already activated it; failed activation is reported explicitly. A served mismatch
for 15 minutes is critical. Production TURN uses the idle activation timer below. DEV retains its separate
pending marker and zero-allocation activation procedure. Monitor both marker age and the still-served
chain; never restart active allocations to clear an alert. Marker pending for an hour
warns; an invalid or at-most-14-day served TURN certificate remains critical even when
its disk replacement is valid.

### Selectel production TURN certificate activation

The Certbot deploy hook for `turn.honeyschool.ru` and the minute timer share
`/usr/local/sbin/honey-school-activate-turn-certificate` and an exclusive lock
in `/var/lib/honeyschool/coturn-certificate`. The worker records a pending
generation, checks the trusted chain, name, lifetime and matching key, and
publishes both runtime files by exchanging protected directories. Existing
Certbot archives remain on Selectel. The timer catches a missing hook call and
recovers existing pending work on installation or after reboot.

Each minute `honey-school-turn-certificate.timer` starts the oneshot service.
When a replacement is needed, the worker validates the production unit, its
configured listener/relay ports, kernel sockets and control queues. Activity or
missing evidence defers activation. An idle worker sends SIGUSR2 to the verified
coturn main process through a pidfd. A fresh trusted SNI handshake on TCP 5349
must return the expected leaf fingerprint before the persistent request and
legacy monitoring marker are cleared. A retry after a successful signal can
verify the certificate without signalling again. Check failures remain visible
in the service journal and pending/mismatch certificate metrics.

Deliver from the reviewed numeric infra release with the existing
`scripts/apply-certificate-lifecycle-release.sh` wrapper. Add
`--turn-only --owner selectel` to its check, approved apply and repeat check
commands. The tag installs the hook, helper and timer for the production relay.
Before installation verify the production peer fingerprint against the Certbot
and runtime files and retain a root-only backup of the existing hook, units and
certificate material on Selectel. Check `systemctl list-timers honey-school-turn-certificate.timer`,
`systemctl show honey-school-turn-certificate.service -p Result` and
`journalctl -u honey-school-turn-certificate.service`. Verify the public
certificate from outside Selectel and repeat the focused authorized TURN/TLS
allocation/data check in a quiet window. Normal delivery does not rotate a
working certificate or restart coturn. Roll back through the scoped Ansible
owner by disabling the new timer and restoring the previous hook. Preserve
the current certificate pair and any pending request for manual activation.

### Alerts and acceptance

Existing monitoring rules evaluate at least once per minute and use the existing
Alertmanager route. Certificate warning/critical thresholds are 30/14 days for disk
or served chains. Invalid chain/name/expiry is critical. Renewal/rehearsal failures
warn without waiting for expiry and become critical after 24 hours. Expected-inventory
recording rules detect missing series independently of the failed collector. Health
older than two hours, eligibility older than 26 hours and rehearsal older than eight
days fail freshness checks. Re-publishing an old value never refreshes observation
success. Monitoring does not issue certificates or restart services.

Acceptance requires: complete inventory; enabled/persistent timers; safe eligibility
checks and staging validation; verified served chains; controlled near-expiry, invalid,
missing/stale and activation-mismatch fixtures; and approved firing/resolved receiver
delivery. Do not send test notifications or emails without the appropriate explicit
authority and test recipient. Public readiness is not authenticated acceptance.
Verify application login and Mailjet separately: harmless authenticated `[]` callback
must return 200, missing/wrong credentials 401, all seven expected registrations must
be healthy, and an actual approved provider event must be received and processed
independently of polling. Do not claim success from `alive` or an empty callback alone.

Rollback only task-changed nginx/configuration/scheduler/rules through their reviewed
owners, retaining valid renewed chains, the pre-existing Certbot schedule, unrelated
alerts and protected backups. Never disable global renewal as a shortcut. A temporary
coverage reduction needs an owner/restoration deadline and keeps prevention acceptance
pending. Record source/release/target SHAs, focused checks, acceptance gaps and remote
`develop` ancestry/content evidence. Recovery alone does not close the hotfix.

### Certificate hotfix delivery status — 2026-10-19

The shared AX41 certificate has been renewed through the original eight-name lineage
and now expires 2027-01-17 09:53:52 UTC. Infra-only release/01.007.20 owns the scoped
HTTP-01 repair and certificate monitoring overlay; all product children, images and
the operational platform baseline remain release/01.007.19. All 11 owned lineages
pass strict disk/served health, eligibility evaluation and staging rehearsal.
[Delivery evidence](../migrations/ax41/evidence/20261019-certificate-renewal-production.md)
records gates, authenticated recovery, actual existing Mailjet callback processing,
fixture cleanup and rollback.

External notification acceptance remains open: production Alertmanager's effective
receiver is `noop`, and `monitoring/playsay-telegram-alerts` is absent in both contours.
A healthy chart or firing rule does not prove a delivered alert. After an approved
recipient and protected credential source are supplied, provision the secret through
the current reviewed GitOps secret owner, reconcile Alertmanager through GitOps and
verify one bounded firing/resolved test. Do not follow the historical manual Secret/
rollout snippet as an exception to current GitOps rules, copy an unrelated service's
credentials, print tokens, or send an unsolicited test. Keep notification and coverage
acceptance pending until verified; never disable renewal while awaiting that input.

Certificate inventory recording rules require vmalert remote writes. Configure the
VictoriaMetrics base URL with its existing path prefix; vmalert appends `/api/v1/write`.
Validate the installed binary and query the persisted expected-inventory series, in
addition to PromQL syntax fixtures. See the official
[vmalert remote-write documentation](https://docs.victoriametrics.com/victoriametrics/vmalert/).

## Lesson-safe host maintenance (.21 fallback; superseded by executing owner below)

The dedicated owner is `ansible/playbooks/host-maintenance.yaml`, limited to
`ax41_hosts` or `rf_edges`. It must never run the common/bootstrap/proxy/media roles.
The candidate retains existing product images, guest configuration, certificate
lifecycle, crash recovery and unrelated services. Selectel has no needrestart inspector; do not install one as a hotfix prerequisite.
Its restart discovery is explicitly incomplete while installation and reboot debt
remain visible. The new 99 APT snippet takes
precedence over common's 20 snippet. It keeps daily metadata/download work and
sets periodic installation to zero, shutdown installation to false and unattended reboot to false. The native
upgrade service becomes a non-disruptive observer; its explicit Moscow timer is
03:00 and 04:00 daily with zero randomness and persistent catch-up. Runtime
eligibility is [03:00,05:00) Europe/Moscow with a synchronized clock; catch-up
cannot grant daytime maintenance. A five-minute observer keeps debt visible.

**Historical .21 fallback:** the observer contains no package installation or
service restart operation. Even two fresh zero snapshots cannot authorize work:
admission exclusion is unavailable. This is deferred security work, not patched
runtime or completed autonomous maintenance. Do not enable installation by changing
the 99 snippet or restoring the old upgrade service. Do not substitute a reload
for a library restart. Manual emergency work requires separate authorization and
the current drain, backup and recovery gates.

### Inventory and unresolved capabilities

Before live installation, reconcile actual service units and installed restart
policy versions; the candidate inventory is in the role defaults. AX41 covers
nginx, virtualization, container runtimes and networking. Selectel covers nginx,
production/DEV TURN (`coturn` and `honey-school-dev-turn`), container runtimes
and networking. Reconcile names before each delivery; do not restart a missing unit. Preserve all existing operator needrestart overrides;
the additive snippet marks owned services unselected without blacklisting their
runtime inspection. Validate the installed needrestart version and forced apt-hook
options. Never replace policy-rc.d, intercept systemctl or mask critical services.

Audit **all** apt cron/systemd/custom automation, package hooks, needrestart command
options, reboot paths and operator policy before delivery. A direct package hook
is not contained by needrestart. Unknown entry points must be disabled/deferred
before installing any package; this candidate does not prove that live inventory.
Finish an already-running dpkg transaction rather than killing it. The play refuses
transition while the native upgrade service is active. Check other package owners
and lock holders separately in the approved preflight; no lock is stolen.

Required activity input covers authoritative PROD/DEV access windows with grace,
extensions and next opening, LiveKit rooms/participants, Yjs/game/external channels,
snapshot queue and both TURN allocation surfaces. Unknown deadlines and historical
IN_PROGRESS rows do not grant admission or permit data cleanup. The optional
root-only `activity.json` contract contains exactly two snapshots with `observed_at`,
`authoritative`, complete `counts` (see `SOURCES` in the observer), and a known
`next_opening_at`. Samples must each be <=30s old, >=10s apart, all zero and leave
600s operation bound plus 120s margin before the next opening. Missing, malformed,
future, stale or busy input defers. There is currently **no installed producer or
proven exclusion lease**. The file contract is local validation scaffolding, not
an operational activity source. A guest aggregate producer and its local read
privileges, plus Selectel's fixed authenticated aggregate read route, remain to be
reviewed. Do not transfer DB/Kube/SSH credentials or reuse metrics-import credentials
for reads. No automatic disruptive owner may be added until admission and ongoing
connection/token exclusion are proven together.

### State, monitoring and validation

Root-only `/var/lib/honeyschool/maintenance` owns the advisory lock, atomic state
and metrics. Simulation (`apt-get -s upgrade`) counts pending installations;
`needrestart -b -r l` inspects restart debt without restarting. Failed discovery
preserves existing debt; retries and successful package installation do not reset
restart age. Corrupt existing state fails visibly rather than forgetting old debt.
Aggregate observation time and discovery health are published using the existing
private VM import route (AX41) or protected curl config (Selectel); credentials and
command output are never retained in evidence. Import authority grants no query
rights. Publication failure cannot refresh the central observation timestamp.
A real producer, source freshness and package-list freshness still require live
acceptance; simulation is not a guarantee that every security upgrade is installable.

Production monitoring enables `hostMaintenance.enabled`, checks expected owners
for observations older than 15 minutes, warns on failed discovery, and warns at
24h / escalates at 72h of debt. NIC collection unhealthy/missing/older than 45s also
warns. Alert firing does not authorize maintenance. Existing external receiver
acceptance is pending; do not send unsolicited delivery tests or claim notification
success from local PromQL fixtures.

Local checks (external Ansible Python supplies Jinja2/PyYAML):

```sh
python3 -m unittest discover -s scripts/tests -p 'test_host_maintenance.py' -v
/path/to/ansible/python scripts/tests/check_host_maintenance_alerts.py --promtool /path/to/promtool
scripts/apply-host-maintenance-release.sh --syntax --owner ax41
scripts/apply-host-maintenance-release.sh --syntax --owner selectel --component counters
helm lint helm-charts/monitoring-lite -f helm-charts/monitoring-lite/values-prod.yaml
```

### NIC semantics migration

Only declared external interfaces (`rf_edge_observability_external_interfaces`,
currently eth0) contribute. Read named kernel rx_errors/rx_dropped/tx_errors/
tx_dropped counters and export four components and their exact sum with
`semantics_version="2"`. Do not interpret these as end-to-end loss percentages.
Failed reads emit collection health zero, omit counter values and do not publish
a new healthy observation time. Route probes, imports, timestamps and other host
telemetry retain their existing owner. The narrow `rf-nic-observability.yaml` play
installs only the collector and existing probe script, with no service restart.
The full media role also declares the collector for future source convergence.

Deliver probe and all consumers together. Old unversioned history was packet
traffic and is invalid NIC-loss evidence. Never rewrite it or splice series.
Incident queries select v2 and reset-aware increase, require >=175 observations
in 15 minutes, healthy reads and evidence at both window boundaries (10s tolerance).
Missing or pre-cutover coverage returns NaN/unavailable. Counter reset/reboot is
handled by increase; no continuity offset is added. Preserve all raw historical
series until normal retention expiry.

### Review, delivery and rollback

The wrapper requires a clean published numeric infra release, fixed host group
and `PLAYSAY_MAINTENANCE_APPROVED_RELEASE` for apply. `--component policy` is the
default; `--component counters --owner selectel` selects only the counter play.
Before any remote check/apply, obtain delivery authority, refresh source refs and
review exact source SHA/diff, immutable application refs, backup/schema applicability,
active package owners, all restart paths and aggregate capabilities. Capture protected
policy/unit backups, checksums, service PIDs and timers. Check mode is a preview,
not proof that live candidate units or installed package-hook semantics are valid.
The play installs suppression before scheduler replacement, validates Perl/unit
candidates, reloads the manager and starts only observer timers. No critical restart
handler exists. Missing prerequisites cause failure without installing them.

Rollback through the same reviewed owner: keep the 99 installation/reboot deferral
and non-disruptive upgrade entry point until an equally safe replacement is ready.
Restore only task-owned collector/policy/unit files from protected backups, preserving
state/debt, certs, running services and existing operator overrides. Never blindly
restore unrestricted unattended upgrades. A failed unit validation leaves installation
deferred; repair candidates before manager reload. Revert counter consumers only to
unavailable evidence, never to the packet-derived series. Actual two-host acceptance,
idempotence, fresh metrics/PIDs and remote develop integration remain required.

### .21 protected fallback acceptance (2026-10-23)

The host policy and NIC v2 are installed on AX41/Selectel; production root and
monitoring overlay select .21, with application children/runtime remaining .19.
Both scoped policy previews and the counter preview return changed=0. Critical
service PIDs were preserved; all product containers remained running. Installed
window/clock/activity guard fixtures and offline original package-hook replay pass.
The actual DEV TURN unit is `honey-school-dev-turn`. Selectel lacks needrestart:
its installation/reboot observations are present but restart inspection is unknown.
Do not install prerequisites during lessons to turn a missing signal green.

In the historical .21 fallback there was no executing automatic maintenance stage. Per-owned-service debt,
least-privilege authoritative producers/read routes, complete realtime/TURN coverage,
source freshness and admission exclusion remain pending. Do not equate host aggregate
security debt or a successful timer with completed security maintenance. Pending
reboot/install/restart work must be addressed through a separately verified safe
window; no forced escalation bypass is permitted. External notification delivery
remains unconfigured. See [production evidence](../migrations/ax41/evidence/20261023-lesson-safe-host-maintenance-production.md).

### Executing completion stage (.22 installed; first-night acceptance pending)

The contract is [host-maintenance-control.md](host-maintenance-control.md). The separate `ansible/playbooks/host-maintenance-control.yaml` owns only the infrastructure control plane and aggregate producers. `.22` is installed on AX41, Selectel and both aggregate-only guests; nightly execution is enabled on both hosts. The original .21 suppression remains underneath. Do not treat the new source or a successful simulated package transaction as live acceptance.

Use `scripts/apply-host-maintenance-release.sh --component control --owner ax41|selectel|prod|dev`. It still requires a clean published numeric release and the approved-release environment variable. `PLAYSAY_MAINTENANCE_KEYS_DIR` points to a protected local directory containing four role JSON files; never put their contents in arguments, logs, evidence or Git. The AX41 local/server credential differs from AX41-to-Selectel; Selectel local, Selectel-to-AX41 and both guest producer credentials are distinct. Reuse the same protected set on idempotence/recovery; partial key sets must be recovered as a set rather than regenerated independently.

Bootstrap without `--enable-execution` in this order: AX41, Selectel, PROD producer, DEV producer. Only the trusted control workstation has SSH authority. The guest account has no login shell and can sudo only `/usr/local/sbin/honey-school-maintenance-guest-read` with no arguments; verify an extra argument is denied. That helper uses the guest's existing root-local access for fixed read-only SQL, workload identities and direct per-process private metrics, plus native TURN socket inspection. Cached VictoriaMetrics queries never authorize a zero; each complete read interval must finish before the next begins its ten-second separation. It never emits Kubernetes/DB/SSH credentials or identifiers. Do not replace this boundary with a remote shell or general kubectl/psql sudo grant.

The scoped nginx owner previews a complete temporary configuration tree before changing owned files, keeps protected originals, and uses a graceful reload only when changed. Both cabinet routes must acknowledge 503/Retry-After during the actual nightly fence; do not activate a public fence during lessons merely to test it. Private loopback status is `127.0.0.1:9277/status`. The role-authenticated control prefix is `/__host_maintenance__/` on the existing ops TLS host, fixed to the declared peer IP with normal SNI/certificate verification. It grants no metrics query/import authority. A callback from Selectel verifies the coordinator's matching lease/phase before closing, holding or reopening a barrier.

Before enablement, prove complete independently advancing healthy PROD/DEV/edge/native-TURN observations, exact optional/required service inventory, directional authentication/replay boundaries, local unknown/busy/stale/daytime decisions, unchanged critical PIDs and product imageIDs, and scoped check-mode/idempotence. Apply execution enablement only from the same reviewed release using `--enable-execution`; omit it to keep/restore disabled scheduling. A persistent timer catch-up outside the window must return `outside_window` without a lease or admission marker. Unit calendars retry every ten minutes in hours 03/04 Moscow, with zero randomness; the budget guard deliberately declines late-window attempts. Leave metadata/download and the original installation/reboot suppression enabled.

`coordinator.json`, `worker.json`, `observations.json`, `local.json`, `debt.json`, `auth.json`, `fence.json` and their locks are private durable state under `/var/lib/honeyschool/maintenance`. The separate traversable `/var/lib/honey-school-maintenance-admission/closed` flag contains no secret. Do not delete journals/locks or reset debt to retry. An uncommitted barrier expires after 60 seconds; both hosts persist a non-expiring committed hold before a disruptive step. A crash, corrupt journal or partition after commitment requires safe reconciliation, never lease takeover. Restoration precedes nginx, native TURN and AX41 virtualization/NAT startup. No automatic VM/kernel reboot exists.

APT uses a private verified cache, exact reviewed versions, native frontend/dpkg locks and `--no-download --no-remove --only-upgrade`. The fixed Pre-Invoke owner checks the sealed source/key/config authority, payload/scripts/triggers, dependency closure, package-database cleanliness and fresh coordinator step before the first dpkg invocation. The reviewed needrestart apt-pinvoke is suspended only in that transaction environment; its sealed source fingerprint must remain unchanged. Separate inspection stays list-only. A denied preflight is safe to reopen only when no transaction permit was entered, the database is clean and all installed versions remain the captured old versions. Once entered, finish that same transaction even beyond 05:00; do not kill dpkg, start another batch or initiate a later critical restart. Unknown packages/dependencies/hooks remain explicit debt; this is not an unrestricted full OS upgrade. Extending `config/host-maintenance/*-packages.json` requires reviewing exact source authority, script/trigger hashes and complete dependency closure again.

Per-service mapping inspection does not require installing needrestart on Selectel. Preserve first debt age from existing aggregate evidence where available. A reload or disappearance of one child mapping cannot clear debt while the main process generation is unchanged. Owned inactive optional services remain inactive. An AX41 nginx/libvirt/network restart also requires the existing LiveKit firewall validator to recover; process health alone does not pass that stage. Read-only healthy release may reopen after a completed overrun while carrying later restart/reboot debt. Preserve normal crash recovery and unrelated services; never mask them to make a maintenance test pass.

New central rules are gated by `hostMaintenance.executorEnabled`, enabled in PROD after complete source delivery. The legacy needrestart discovery alert yields to the enabled per-service executor inspector; legacy diagnostic series remain truthful. Check required source freshness, per-service inspection, 24h/72h restart age, observer freshness, stale heartbeat, long-lived fence and recovery-required state. Existing installation/reboot/NIC alerts remain. External notification delivery is still unconfigured and is not implied by firing/resolving local rules.

Focused completion-stage validation:

```sh
python3 -m unittest discover -s scripts/tests -p 'test_host_maintenance*.py' -v
python3 scripts/tests/check_maintenance_ingress_fence.py
/path/to/ansible/python scripts/tests/check_host_maintenance_alerts.py --executor --promtool /path/to/promtool
scripts/apply-host-maintenance-release.sh --syntax --component control --owner ax41
```

The Linux acceptance fixture additionally uses an explicitly disposable Ubuntu container, private network namespace, NET_ADMIN, stdlib Python, nftables and a disposable signed APT repository. `check_maintenance_linux.py` verifies native lock contention, an APT Pre-Invoke window closure before dpkg, a real audited installation and unchanged old library mappings. `check_maintenance_turn_fence.py` verifies existing/new controls are denied and relay traffic survives, including AX41 pre-DNAT. Never run either fixture in a production/root host namespace. No fixture image or dependency enters the deployed application runtime.

For rollback, first disable new scheduling through the reviewed owner while preserving the original `.21` suppression/observer. Never remove an in-flight committed barrier or transaction state. Restore only the scoped control/config/ingress files after package ownership and all serving surfaces are verified; a partial/unknown transaction needs a forward recovery reviewed in the same owner. Keep final release-head develop integration, immutable product parity and actual eligible-window acceptance as separate evidence gates. Do not mark the change complete while that acceptance is pending.

Installed checkpoint 2026-10-23: both execution timers are active, zero jitter, next trigger 2026-10-24 03:00 MSK. Explicit daytime invocations deferred `outside_window` without a lease, barrier or transaction permit. Both privileged readers passed real least-privilege checks, all five activity sources are healthy, nineteen Applications are Synced/Healthy, and seventeen product/data/auth/media containers retain their prior image/process/restart identities. The metadata-only audited plan admits one package on AX41 and two on Selectel, with unknown packages retained as debt. No critical process restarted. Fresh four-database backups and seven schema-status checks passed; see [executor delivery evidence](../migrations/ax41/evidence/20261023-lesson-safe-maintenance-executor-production.md). Actual barrier/installation/runtime-recovery acceptance remains pending until a naturally quiet eligible window. A current-thread follow-up checks at 03:20 and 04:20 MSK; it cannot force or bypass the installed guard.

### Failed libvirt step forward recovery (2026-10-25)

A libvirtd control-process restart can succeed while retained dnsmasq/QEMU descendants remain on old mappings. Cgroup debt is retained; never restart guests or DNS just to clear it. If the exact AX41 libvirtd restart is failed_unsafe with no native jobs, no running executor or package transaction, use only the reviewed `--component recovery --owner ax41` owner with a combined AX41/Selectel inventory from the clean published approved numeric release. Check mode verifies native idle and complete serving health without changing state. Apply first quarantines the new Selectel scheduler, then AX41, leaving suppression/observers/producers and ordinary crash recovery intact. Protected original config/worker/coordinator/fence/debt copies remain on each owning host. Only the same failed owner/lease/step may enter read-only verification; the existing authenticated release protocol must validate fresh complete post-recovery observations before opening both barriers. Native work is never cancelled, repeated or transferred, and debt is never cleared by recovery. The two executor configs remain disabled until the descendant-debt failure handling is delivered and accepted. Product and guest processes are preserved. No manual removal of flags, nft rules, journals or locks is authorized by this procedure.

The repaired inspector separates libvirtd's actionable daemon debt from retained exact `/usr/bin/qemu-system-x86_64` and `/usr/sbin/dnsmasq` descendants, without excluding either from the complete debt metric. Only a healthy changed daemon process with no actionable mappings completes a restart; unresolved descendant debt does not provoke another daemon restart. Any other/unknown member remains actionable or unavailable. Re-enable only through the regular scoped control owner after source/hash, new fields, serving health and idempotence checks.

2026-10-25 recovery checkpoint: the same-owner protocol reopened admission at 04:27:13 MSK after a 03:30:11 start (57m02s). The corrected inspector is installed and both native schedules re-enabled after actual field/hash checks; complete descendant debt remains visible but cannot cause repeated libvirt restarts. The follow-up checks every ten minutes during hours 03/04 and follows any final in-flight operation to a known safe outcome. See [incident and recovery evidence](../migrations/ax41/evidence/20261025-libvirt-descendant-debt-recovery.md). Do not describe recovery as completion of the remaining Selectel critical-restart acceptance.

2026-10-26 proof-order correction: validate complete healthy source schemas/ages/lookahead before checking fence epochs, and classify busy/quiet only once every read began after closure. A pre-fence positive ingress read must cause bounded observations_precede_fence waiting, not masquerade as a new post-fence connection or a zero baseline. Missing, unhealthy, malformed/stale sources, positive post-fence activity and busy pre-claim snapshots still deny work. Counters, producer intervals, admission enforcement, locks and two-zero spacing are unchanged. Regression tests preserve the input object, reject both actual busy paths and prove a pre-fence read is not the first zero.

2026-10-26 proof-client correction: after a valid first zero/spacing result or generation rebaseline, wait 13 seconds (ten-second minimum separation plus collector cadence) rather than issue redundant three-second drain RPCs. Pre-fence source advancement retains its short retry. The 45-second bound is checked before each request, sleeps are capped, and synchronized-window checks run again after waiting. Any current busy/unknown result still aborts. For an unusable grant that never started work, persist verifying before the exact completion acknowledgement, then use the existing verified release protocol; do not take the bare pre-reservation abort path or claim a library update. No counters, sampling intervals, source rules, admission or critical-step guards change.


### Selectel completed coturn / ungranted commit recovery (2026-10-27)

The same published scoped recovery owner additionally supports only Selectel recovery_required/runtime_not_verified on coturn when AX41 is committing, the current step equals the acknowledged successful last-completed coturn step and both worker identities match. No new grant exists. Check mode proves native idle, package database/locks, complete serving observations and healthy updated coturn. Apply quarantines Selectel then AX41, preserving protected original configs/journals/debt. AX41 changes only that exact same-owner completed commit to verifying; a final Selectel stage invokes the existing authenticated verified release using its original lease. No native operation is repeated or transferred, and no manual journal/flag/nft deletion is permitted. A current uncompleted grant, mismatched identity, unknown source or native job denies recovery. Keep schedules disabled until the ungranted-commit rollback fix is installed and verified.

The corrected coordinator returns an aborted pre-grant commit to verifying after an earlier completed step, or fenced before any step; it retains committed barriers and all positive/unknown-activity denials. Grant creation remains atomic and native work still requires a fresh preflight.

For a transient native/package denial in the final Selectel recovery stage after AX41 already entered verifying, resume only the published recovery playbook with the same protected inventory, rf_edges limit and `--start-at-task 'Read bounded recovery phase'`. The final script rechecks native idle, matching lease/worker, disabled scheduling and serving health before the existing protocol. Do not rerun an unsupported takeover or mutate state manually. See [incident evidence](../migrations/ax41/evidence/20261027-selectel-ungranted-commit-recovery.md).


### Teacher MCP on DEV

Follow [teacher MCP](teacher-mcp.md) for private TLS, identity, migration and rollback. DEV uses the existing Keycloak CNPG cluster with a separate database. Disable external catalog classification before deploying the gateway. Publish the exact candidate through the module jobs, gateway first and web last. Keep MCP disabled through the image rollouts. Enable the private listeners in order after the image checks, then enable the gateway. Validate both DEV origins and revoke the test connection.

### Native maintenance acceptance completed (2026-10-29)

The normal 03:40 Selectel timer restarted systemd-networkd at 03:40:46 MSK, proved its new process generation and cleared actionable service debt. Both barriers reopened through the regular verified release; no heartbeat critical retry was used. PROD/DEV authenticated two-participant browser acceptance passed on both public routes, including increasing audio/video RTP in both directions and selected RF TURN relay candidates. Disposable accounts/lessons/profiles were removed through supported APIs; retained native TURN socket observations were never forced to zero. AX41 QEMU/dnsmasq descendant debt remains visible and non-restartable. Both 03:50 native timers reported no_eligible_debt without a repeated restart. Preserve the ordinary 03:00–05:00 MSK systemd schedules and existing guards. Full evidence, test-runner limitations, product .23 preservation and cleanup are in [native completion evidence](../migrations/ax41/evidence/20261029-lesson-safe-maintenance-acceptance.md). External notification receiver delivery remains unconfigured.

### Material storefront and teacher MCP, candidate 01.009.00

The combined candidate keeps external classification off in DEV and PROD. The previous DEV pilot allowlist is retained. Verify the storefront and MCP migrations together and keep the external worker disabled when rolling back to a version without exclusions or `NO_MODEL_CALLS`. Check the shared catalog, reviewed picture permissions and a teacher's manual correction before enabling publication.

See [teacher-mcp.md](teacher-mcp.md) for private TLS routes, separate per-environment credentials, database migration, acceptance and rollback. Disabled by default. The release pointer has not changed.
