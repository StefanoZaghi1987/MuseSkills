# Installation and selective sync

You do not install everything. You choose item by item, at first install and at every later synchronisation: add this, remove that, update the other, leave the rest as it is. Nothing updates or disappears silently.

The prompt below is a **reusable tool**, not a one-time installer. Paste it again whenever you want: it checks what you already installed, what is new, what changed and what could be updated, explains each item and how it is used so you can judge whether it serves you, and lets you add tools, remove them, update them or revise their configuration. First use installs; every later use synchronises.

## Map

- [Before you paste the prompt](#before-you-paste-the-prompt) shows the choice sequence in plain words.
- [The short way: one prompt to your Muse](#the-short-way-one-prompt-to-your-muse) is the copyable install and sync prompt in English and Italian.
- [How selective sync works](#how-selective-sync-works) explains item choice, enhancer levels, companions and refusals.
- [Register schema and sync protocol](#register-schema-and-sync-protocol) defines the local register, migration, conventions and hashes.
- [Consumer scan](#consumer-scan-realignment-is-behaviour-not-only-parity) defines realignment proof when a rule changes.
- [Customisation and updates](#customisation-and-updates) defines merge, overwrite and keep-yours.

Reading paths: to install or sync, read the short way and then let the prompt drive. To judge a companion or enhancer choice, read the [comparable tool profiles](workflow-orchestration.md#choices-you-can-refuse) first. Then read how selective sync works and [external tools](external-tools.md). To audit a register or a rule change, read the register protocol and the consumer scan. For workflow orchestration behaviour and its changed-rule manifest, read [workflow orchestration](workflow-orchestration.md).

## Before you paste the prompt

The prompt does the detailed work. This table shows the choices you will meet, in order. The [workflow guide](workflow-orchestration.md#choices-you-can-refuse) explains each workflow tool before you decide.

| Step | You decide | What refusal means |
| --- | --- | --- |
| 1. Items | Which skills, Space templates and automations to add, update, remove or keep | That item stays absent or unchanged |
| 2. Modules | Whether a chosen skill also gets its Space or automation | The skill still works in chat |
| 3. Level One enhancers | Optional specialist skills proposed with their item | The named generic fallback governs |
| 4. Companions | Each external source copy separately | The heart stays complete, with the declared loss |
| 5. Conventions | Each always-active fragment separately, after seeing its exact text | That automatic reminder stays inactive |
| 6. Configuration | Only the minimum settings for chosen items | General defaults apply where declared |
| Later: Level Two enhancers | One specialist skill when a route first needs it | The named generic fallback governs |

Four words recur. The **catalog** is the repository list of items and declarations. The **register** is your local record of choices. A **hash** is a fingerprint of file contents. It shows whether contents changed. A **pin** is the exact approved version of an external source.

## The short way: one prompt to your Muse

Copy this prompt into your Muse chat. It works in English and tells Muse to answer in your language.

```text
Please look at the public repository https://github.com/StefanoZaghi1987/MuseSkills
and explain it to me in the language I am writing in now; if that is not clear,
ask me which language I prefer before explaining.

First check the local install register described in docs/installation.md.
If it exists, explain only what is new or changed since it was written,
unless I ask for the full picture. If it does not exist, explain, in clear
and well-structured language:
1. what the repository is for;
2. which skills, Space templates and automation recipes it contains, and what each one does;
3. which items are optional modules of which skill;
4. what personal data each item asks for, separating necessary, optional and never requested,
   and how it behaves with zero stored, partial and complete data;
5. the portability label of each item and its prerequisites.

Then check your local install register for this repository, if one exists.
- First time: ask me, item by item, what I want to install.
- Later times: show me what I already have installed and at which version, what is new
  in the repository, what changed in items I have, and what could be updated, added
  or removed. Explain anything new or changed and how it is used, so I can judge
  whether it serves me, then ask me item by item: add, update, remove, keep as is,
  or revise its configuration.

Compare three hashes for every installed item: catalog, register and installed
files. Installed files differing from the register mean local modifications:
offer me merge, overwrite or keep-yours per item, show conflicts one by one,
and list exactly what overwrite would lose. A documentation-only change does
not reopen a declined choice; a refused update is remembered by its hash.
If the register is corrupt or its schema unknown, stop and report, guessing
nothing. Pin installation to the release tag or commit I approved. Review
executable content and agent instructions, listing new scripts, network hosts,
downloads and permissions. External tools and models each item needs must be
declared with origin and licence, and installed through the item's simplified
setup cycle with a final verification, asking me before any download.
External enhancer skills declared in the catalog, such as wait-what and
show-me, are proposed with origin and licence, installed only from their
origin, single-skill perimeter, pinned to the tag or commit I approve,
and only if I confirm, and never required: declining them leaves each
item fully working on its own core. Tell me honestly that the originals
are user-invoked as published; the preventive layers run on the core
fallback unless I confirm the local adaptation that makes them visible
and model-invocable with a registered alias and standing rule. Verify by state after installing: adapted, visibility
in your skill list plus a test invocation with the expected preventive
or view-only outcome; not adapted, no model invocation attempted or
claimed and the fallback recorded as governing. Record origin, pin,
alias, invocation state and verification in the register under
external_enhancers; record my declines there too. Before proposing an enhancer, explain to me in plain words what it is, that it is optional, what changes if I install it and what happens if I do not, how I can invoke it myself, and that the adaptation is registration, visibility and a standing rule in my configuration, re-applied at every sync, not a modified copy to maintain. On sync, propose a
changed enhancer version, re-apply or re-confirm its adaptation and
re-verify; on removal, remove its alias and standing rule only as I
confirm. Enhancers declared at Level One are proposed with the item
that declares them, each refusable on its own; Level Two enhancers
are declared in the catalog and proposed only when a declared route
first requires one, never proposed is not refused, and the register
keeps the two states apart. A companion is an optional external source
repository that can deepen an item; vendoring means keeping a pinned
local copy of it with its licence shown, never copying it into this
package. All three declared companions are proposed in
selective installation as vendoring with origin, licence and approved
pin shown, each refusable on its own, never installed silently and never
copied into this package, and my refusal of each is recorded per pin
under companions and proposed again only on material change. Refusing
the software-workflow companion leaves the item's own heart complete for
the essential, with the loss declared before I choose. The execution
companion prepares and closes the run of an approved development plan
and scales down, so a plan of one or two units (one unit is one piece
of the plan) needs no preflight (checks before the run) and is
proposed as a single session; installing it does not choose the
execution form, which is chosen at the plan gate (the checkpoint where
I approve the plan) with a motivated
comparison and the single session always among the alternatives, and
refusing it leaves the other execution forms governing. Declare its
platform limits before I choose: context hooks and paid-session scripts
are Claude Code mechanisms, and paid sessions, unattended work and
parallel writers each need my explicit yes. No token saving is
guaranteed. The document companion, ClaudeSkills, is the source of nine
declared Level Two enhancers, seven document skills and two consolidation
skills at closing. Accepting it only keeps the source locally and enables
none of the nine: each enhancer is proposed on its own when a declared
route first requires it, and is then made invocable from the vendored copy
with its platform alias and any local adaptation recorded and verified.
Refusing the companion refuses no enhancer, which can be installed alone
from the origin at the same pin; one skill never has two installation
paths. Declare its platform limits before I choose: the consolidation
skills need local files, a local git repository, Python 3.12 or newer and
their documentation-lifecycle files beside them, and the document skills
build Word, PDF or Markdown with the platform document tools or local
Python libraries, asked before any download.
Realignment is behaviour, not only parity: when a rule changed, take the
changed-rule manifest from the release (rule, superseded formulations and
variants, expected consumer kinds), discover the operative consumers —
scheduled jobs, canonical prompts, conventions, Spaces, automations and
saved instructions — scan them, show me each superseded formulation,
update it or record a declared exception only as I confirm, name what
you could not search, and prove the new behaviour with a real or
controlled run. Record consumers, states, exceptions and the proof in
the register under consumers. Installed-item parity alone does not
close a sync that changed a rule, every expected consumer kind reconciled, gate outcome
favourable, and a scan with unsearched consumers stays open.
Before applying anything, verify this is the repository I named, review any
executable content you are about to install, check prerequisites, and keep a
backup of the current state so every change can be rolled back. Also propose, once, the context-transparency convention in
docs/agent-behaviour.md: show me exactly the fragment that would be added to
my instance rules, apply it only if I confirm, and record my choice, the
configuration and the fragment hash in the register under conventions,
following the state transitions in docs/installation.md; do not propose it again
unless the fragment itself changes. Also propose, once and separately,
the workflow-orchestration convention in docs/agent-behaviour.md, the
always-active fragment that declares the route before non-trivial
work: show me exactly that fragment and its destination, apply it
only if I confirm, and record my choice, configuration and fragment
hash under conventions with its own key; consent and refusal are
independent from the context-transparency convention, declining one
never declines the other, and neither is proposed again unless its
own fragment changes. Apply only
what I confirm, and ask separately before deleting configuration or data. For each item I choose, ask me only the minimum
configuration it needs, explain what each choice changes, and verify the result
with a small test case. Update the local register after every change, recording
items, versions, modules and choices I declined. Never install, update, remove
or reconfigure anything I have not confirmed, and never ask me again about a
choice I already made unless the item itself changed.
```

The same prompt in Italian, for Italian-speaking users. The logic is identical; Muse still answers in the language you write in.

```text
Guarda il repository pubblico https://github.com/StefanoZaghi1987/MuseSkills
e spiegamelo nella lingua in cui ti sto scrivendo ora; se non è chiaro,
chiedimi prima in che lingua preferisco la spiegazione.

Prima controlla il registro locale di installazione descritto in docs/installation.md.
Se esiste, spiegami solo cosa c'è di nuovo o cambiato da quando è stato scritto,
a meno che io chieda il quadro completo. Se non esiste, spiegami in modo chiaro
e ben strutturato:
1. a cosa serve il repository;
2. quali skill, template di Space e ricette di automazione contiene, e cosa fa ciascuna;
3. quali voci sono moduli opzionali di quale skill;
4. quali dati personali chiede ogni voce, separando necessari, opzionali e mai richiesti,
   e come si comporta con zero dati memorizzati, dati parziali e dati completi;
5. l'etichetta di portabilità di ogni voce e i suoi prerequisiti.

Poi controlla il tuo registro locale di installazione per questo repository, se esiste.
- Prima volta: chiedimi, voce per voce, cosa voglio installare.
- Volte successive: mostrami cosa ho già installato e a quale versione, cosa c'è di nuovo
  nel repository, cosa è cambiato nelle voci che ho e cosa si potrebbe aggiornare,
  aggiungere o rimuovere. Spiegami ogni novità o cambiamento e come si usa, così posso
  capire se mi serve, poi chiedimi voce per voce: aggiungere, aggiornare, rimuovere,
  lasciare com'è o rivedere la configurazione.

Confronta tre hash per ogni voce installata: catalogo, registro e file
installati. File diversi dal registro significano modifiche locali: offrimi
merge, sovrascrittura o mantenere la mia versione, voce per voce, mostra i
conflitti uno per uno ed elenca esattamente cosa perderei con la sovrascrittura.
Un cambiamento solo documentale non riapre una scelta rifiutata; un
aggiornamento rifiutato è ricordato dal suo hash. Se il registro è corrotto o
lo schema sconosciuto, fermati e riferisci senza indovinare. Fissa
l'installazione al tag o commit che ho approvato. Rivedi contenuti eseguibili
e istruzioni per l'agente, elencando nuovi script, host di rete, download e
permessi. Strumenti e modelli esterni vanno dichiarati con origine e licenza
e installati con il ciclo semplificato della voce, con verifica finale,
chiedendomi prima di ogni download. Le skill potenzianti esterne dichiarate
nel catalogo, come wait-what e show-me, vanno proposte con origine e
licenza, installate solo dalla loro origine, perimetro di una sola skill,
fissate al tag o commit che approvo, e solo se confermo, e non sono mai un
requisito: rifiutarle lascia ogni voce pienamente funzionante con il suo
nucleo. Dimmi onestamente che le originali sono invocabili solo
dall'utente così come pubblicate; gli strati preventivi girano sulla
riserva del nucleo, a meno che io confermi l'adattamento locale che le
rende visibili e invocabili dal modello, con alias registrato e regola
permanente. Dopo l'installazione verifica per stato: adattata, visibilità
nella tua lista di skill più un'invocazione di prova con l'esito
preventivo o solo-vista atteso; non adattata, nessuna invocazione del
modello tentata o rivendicata e riserva registrata come governante.
Registra origine, pin, alias, stato di invocazione e verifica nel
registro sotto external_enhancers; registra lì anche i miei rifiuti. Prima di proporre una potenziata, spiegami in parole semplici che cos'è, che è facoltativa, cosa cambia se la installo e cosa succede se non la installo, come posso richiamarla io stesso, e che l'adattamento è registrazione, visibilità e regola permanente nella mia configurazione, riapplicati a ogni sincronizzazione, non una copia modificata da mantenere.
Alla sincronizzazione proponi una versione cambiata della potenziata,
riapplica o riconferma il suo adattamento e riverifica; alla rimozione
rimuovi alias e regola permanente solo come confermo io. Le potenziate
dichiarate a Livello Uno vanno proposte con la voce che le dichiara,
ciascuna rifiutabile da sola; quelle a Livello Due sono dichiarate in
catalogo e proposte solo quando una route dichiarata le richiede per
la prima volta, mai proposta non significa rifiutata, e il registro
tiene i due stati separati. Un compagno è un repository sorgente
esterno opzionale che può approfondire una voce; vendoring significa
tenerne una copia locale fissata a un pin, con la licenza mostrata,
senza mai copiarlo in questo pacchetto. Tutti e tre i compagni dichiarati
vanno proposti in installazione selettiva come vendoring con origine, licenza
e pin approvato mostrati, ciascuno rifiutabile da solo, mai installati
in silenzio e mai copiati in questo pacchetto, e il mio rifiuto di
ciascuno è registrato per pin sotto companions e riproposto solo a
cambiamento materiale. Rifiutare il compagno per il workflow software
lascia il cuore della voce completo per l'essenziale, con la perdita
dichiarata prima che io scelga. Il compagno di esecuzione prepara e
chiude la run di un piano di sviluppo approvato e scala verso il basso,
così un piano di una o due unità (un'unità è un pezzo del piano) non
richiede preflight (controlli prima della run) ed è proposto
come sessione singola; installarlo non sceglie la forma di esecuzione,
che si sceglie al gate del piano (il punto di controllo in cui approvo
il piano) con una comparazione motivata e la
sessione singola sempre tra le alternative, e rifiutarlo lascia
governare le altre forme di esecuzione. Dichiara i suoi limiti di
piattaforma prima che io scelga: hook di contesto e script che aprono
sessioni a pagamento sono meccanismi Claude Code, e sessioni a
pagamento, lavoro non presidiato e scrittori paralleli richiedono
ciascuno il mio sì esplicito. Nessun risparmio di token è garantito. Il
compagno documentale, ClaudeSkills, è la sorgente di nove potenziate
dichiarate a Livello Due, sette skill documentali e due di consolidamento
alla chiusura. Accettarlo tiene solo la sorgente in locale e non abilita
nessuna delle nove: ogni potenziata va proposta da sola quando una route
dichiarata la richiede per la prima volta, e poi va resa invocabile dalla
copia locale, con alias di piattaforma e adattamento locale registrati e
verificati. Rifiutare il compagno non rifiuta nessuna potenziata, che può
essere installata da sola dall'origine allo stesso pin; una skill non ha
mai due strade di installazione. Dichiara i suoi limiti di piattaforma
prima che io scelga: le skill di consolidamento richiedono file locali, un
repository git locale, Python 3.12 o successivo e i loro file di ciclo di
vita della documentazione accanto a loro, e le skill documentali
costruiscono Word, PDF o Markdown con gli strumenti documentali della
piattaforma o con librerie Python locali, chieste prima di ogni download.
Il riallineamento è comportamento, non solo parità: quando una regola è
cambiata, prendi il manifesto delle regole cambiate dal rilascio (regola,
formulazioni superate e varianti, tipi di consumatore attesi), scopri i
consumatori operativi — lavori schedulati, prompt canonici, convenzioni,
Space, automazioni e istruzioni salvate — cercali, mostrami ogni
formulazione superata, aggiornala o registra un'eccezione dichiarata solo
come confermo io, nomina ciò che non hai potuto cercare, e prova il nuovo
comportamento con un'esecuzione vera o controllata. Registra consumatori,
stati, eccezioni e prova nel registro sotto consumers. La sola parità
delle voci installate non chiude una sincronizzazione che ha cambiato una
regola, ogni tipo di consumatore atteso riconciliato, esito del gate (punto di controllo con approvazione) favorevole, e una scansione con consumatori non cercati resta aperta.
Prima di applicare qualsiasi cosa, verifica che sia il repository che ho indicato,
rivedi ogni contenuto eseguibile che stai per installare, controlla i prerequisiti
e conserva un backup dello stato attuale, così ogni cambiamento è reversibile.
Proponi anche, una sola volta, la convenzione di trasparenza del contesto in
docs/agent-behaviour.md: mostrami esattamente il frammento che verrebbe
aggiunto alle regole della mia istanza, applicalo solo se confermo, e
registra nel registro, sotto conventions, la mia scelta, la configurazione
e l'hash del frammento, seguendo le transizioni di stato in
docs/installation.md; non riproporla a meno che il frammento stesso cambi. Proponi anche, una sola volta e separatamente,
la convenzione workflow-orchestration in docs/agent-behaviour.md, il
frammento sempre attivo che dichiara la route prima del lavoro non
banale: mostrami esattamente quel frammento e la sua destinazione,
applicalo solo se confermo, e registra scelta, configurazione e hash
del frammento sotto conventions con la sua chiave; consenso e rifiuto
sono indipendenti dalla convenzione di trasparenza del contesto,
rifiutarne una non rifiuta mai l'altra, e nessuna delle due va
riproposta a meno che il suo frammento cambi. Applica solo
ciò che confermo, e chiedimi separatamente prima di cancellare
configurazione o dati. Per ogni voce scelta chiedimi solo la configurazione
minima che serve, spiegami cosa cambia ogni scelta e verifica il risultato con un
piccolo caso di prova. Aggiorna il registro locale dopo ogni cambiamento, registrando
voci, versioni, moduli e scelte che ho rifiutato. Non installare, aggiornare, rimuovere
o riconfigurare nulla che io non abbia confermato, e non richiedermi una scelta già
fatta a meno che la voce stessa sia cambiata.
```

One canonical prompt is enough: the instruction to answer in the user's language travels inside it, so separate translations of the logic would only drift apart. The Italian version exists because a ready prompt in your own language lowers the first step, not because the behaviour differs.

## How selective sync works

```mermaid
flowchart TD
    A[catalog.json in the repository] --> C[Your Muse compares]
    B[Local install register in your instance] --> C
    C --> D[New items to add]
    C --> E[Updates available]
    C --> F[Installed items to keep or remove]
    D --> G{You confirm item by item}
    E --> G
    F --> G
    G --> H[Only confirmed changes are applied]
    H --> B
```

- **`catalog.json`** in the repository lists every installable item: skill, Space template, automation recipe, with type, version, portability, dependencies, enhancements, prerequisites and a **content hash** of the item's files. The validator checks that the catalog matches the real contents and that every hash is current, so a change is detected even without a version bump.
- **`enhanced_by`** names items that make this item better without being required by it, for example a shared method skill. In selective install the enhancer is proposed together with the item, never installed silently and never required: declining it leaves the item fully working on its own core. Generated core copies travel inside the designated skill folders and their single-item archives; the one editable source under `shared/` is authoring material, not a catalog item, and is not installed separately. In sync it is treated as its own item with its own choices, and removing it later does not break the item it enhanced. `depends_on` is the opposite relation: a real requirement, installed or the item does not work.
- **`external_enhancers`** names third-party skills outside this catalog. They improve an item without being required by it. Each declaration carries its layer, origin, path in the origin repository, licence and installation.
  - Before proposing one, the agent explains it in plain words. It says what the sister skills are and that they are optional. It says what changes if installed: direct use for their layers under the recorded adaptation. It says what happens if not: the rigorous internal fallback governs; the absent piece is the sister skills' specialist depth, declared before the choice. It says you can invoke the originals personally. It also explains the adaptation. Adaptation is a register entry, visibility and a standing rule in your configuration. It is re-applied at every sync. It is not a modified copy to maintain.
  - They are proposed in selective install with origin and licence shown. They are installed only from their origin. The perimeter is one skill. Installation is pinned to the approved tag or commit. It happens only on confirmation. They are never copied into this package. Declining one is recorded like any declined choice. The item remains fully working on its own core.
  - Every item carrying the output quality core declares `wait-what` and `show-me`. `wait-what` covers language and context, with MIT licence. `show-me` covers the visual layer, also with MIT licence. As published, both originals are user-invoked (`disable-model-invocation: true`). `wait-what` is reactive. `show-me` asks for brief prose. Without the confirmed local adaptation in [external-tools.md](external-tools.md), the core fallback governs the preventive layers. That adaptation makes them visible and model-invocable where the platform allows. It registers an alias. It adds the standing rule that wait-what logic is preventive and show-me governs the view only. Without it, the originals stay user-invoked.
  - After installation, the agent verifies by state. Adapted means visibility in its skill list, by canonical name or register-matched alias. It also means a test invocation with the expected preventive or view-only outcome checked. Not adapted means no model invocation is attempted or claimed. The user-invoked state and governing fallback are recorded. Origin, pin, alias, invocation state and verification are recorded in the register under `external_enhancers`.
  - A sister skill is opened and used directly only under the recorded adaptation. It must be visible in the agent's skill list. The name may be canonical or a register-matched alias. It must be model-invocable. The direct use happens with the core prevailing in conflict. In that state, a visible unadapted original stays user-invoked. The fallback applies. That fallback is declared once per conversation or run only in two cases. Configuration says a sister is installed but invisible, or you ask. On sync, a changed enhancer version is proposed. Its adaptation is re-applied or re-confirmed. Verification runs again. On removal, its alias and standing rule are removed on confirmation. An agent never claims an installed-but-invisible state without a source.
- **Enhancer levels and declared companions.** An item may declare external enhancers at two levels. Each declaration carries level, phase, regime, artefact, signal and non-use condition. It also carries generic fallback and approved pin, beside the fields above. The catalog is the single source for every field. The readable signal table is generated from it. The licence is verified at origin at that pin.
  - **Level One** enhancers are proposed with the item. Each is refusable on its own. Level Two enhancers are declared in the catalog. They are proposed only when a declared route first requires one, with the same discipline. That is why never proposed does not mean refused. The register keeps the two states apart. A refusal is recorded per pin. It is proposed again only on material change.
  - Each declared companion is a source repository. It carries origin, path, licence, approved pin and `source_documents`. Those documents are enumerated in `catalog.json`, relative to that path. All three companions are proposed in selective installation. They are offered as vendoring: a pinned local copy of the source, with its licence shown. Each is refusable on its own. None is installed in silence. None is copied into this package.
  - The software-workflow companion carries the detailed software meaning. Refusing it leaves the item's heart complete for the essential. The loss is declared before the choice.
  - The execution companion prepares and closes the run of an approved development plan in general. It scales down. A plan of one or two units needs no preflight. One unit is one piece of the plan. Preflight means checks before the run. Such a plan is proposed as a single session. Installing the companion does not choose the execution form. The form is chosen at the plan gate, the checkpoint where you approve the plan. The choice uses a motivated comparison. The single session is always among the alternatives. The companion never declares the route or approves the work. It never writes the specification or the plan. It never builds the units. Refusing it leaves the other execution forms governing. No token saving is guaranteed. Its platform limits are declared in the proposal. Claude Code context hooks and paid-session scripts are named. Paid sessions, unattended work and parallel writers each need an explicit yes.
  - The document companion is the source of nine Level Two enhancers. Seven are document skills. Two are consolidation skills at closing. Each skill has one installation path. Accepting the companion vendors the source and enables none of them. Each enhancer is proposed on its own when a route first requires it. It is then made invocable from the vendored copy. Alias, recorded adaptation and verification apply. Refusing the companion refuses no enhancer. An enhancer can be installed alone from the origin at the same pin. Platform limits are declared in the proposal. Consolidation skills need local files, a local git repository and Python 3.12 or newer. Their documentation-lifecycle files must sit beside them. Document skills build Word, XLSX, PDF or Markdown. They use platform document tools or local Python libraries. A missing library is asked about before any download. Companion choices are recorded in the register under `companions`, schema version 3 below.
- **Versions move with every release.** A release-bearing change writes the next package version, and the version of each changed item, in `catalog.json` before merge. The tag and the GitHub Release then carry that same version, after their separate approvals. Until that release exists, a branch tree can declare a version newer than the latest release archives. Sync compares content hashes, so a change is detected and proposed even when a version number does not move.
- **The local install register** lives in your instance at a fixed place, `musesskills/install-register.json` in your Muse workspace, never in the repository. Its schema: repository URL, and per item the id, installed version, content hash, modules, configuration choices and declined choices, with dates. A fixed place and schema mean a later chat, or a new instance with the register restored, finds the same state instead of proposing everything again. The register reveals your tools and choices: treat it as personal data.
- **Synchronisation** compares the two and presents the choices. Applying a choice updates the register. Declining leaves everything untouched and is remembered as a choice, not treated as an error.
- **The always-active conventions** are not catalog items; they are the two fragments in [agent-behaviour.md](agent-behaviour.md), context transparency, explained in [context-transparency.md](context-transparency.md), and workflow orchestration, which declares the route before non-trivial work. Each is always on only once installed: declined, removed or never synchronised means not active. The installer proposes each once, separately, shows exactly what will be added to the instance rules, and applies it only on confirmation. Consent and refusal are independent per convention: accepting or declining one never accepts or declines the other. The register records each under `conventions` with its own key, with the schema and state transitions defined under "Register schema and sync protocol" below. Each is proposed again only when its own fragment's hash differs from the last considered hash recorded there, because any change to the fragment is a behaviour change; a change to the explanatory guide alone is documentation and does not reopen a declined choice.

## Modules and dependencies

Every skill works alone in chat. A Space template adds a persistent surface; an automation recipe adds scheduled background work. Modules declare the skill they depend on: choosing a module proposes its skill, removing a skill warns about its modules. Removing an item removes the skill and, only if you confirm, its Space and automation. Configuration and personal data stay until you explicitly ask to delete them, so reinstalling later finds your choices again.

## Data levels, in one paragraph

Each item declares every data field it could use as necessary, optional or never requested, and works with zero data, partial data and complete data. The installation prompt asks only the minimum configuration for the items you chose and explains what each answer changes. You can share less and still use the tool, with reduced functions declared in advance.

## Manual installation

Release archives are built by `build_skills.py` and attached to GitHub Releases, one zip per catalog item: skills, Space templates and automation recipes. Manual installation means giving the archive, or this repository, to your Muse and asking it to install the items you name. The prompt above is the supported path, because it also creates the local register that selective sync needs.

## Register schema and sync protocol

The register is your local memory of choices. It prevents the installer from asking the same settled question again. It also shows what changed, what was refused and what still needs proof. Read the example by section:

| Section | What it records |
| --- | --- |
| `items` | Installed or declined catalog items, versions, hashes and modules |
| `external_enhancers` | Optional outside skills, level, pin, alias, invocation and verification |
| `companions` | External source copies, approved pin, vendoring path and source hashes |
| `local_overrides` | Declared local corrections that must be reapplied at sync |
| `consumers` | Changed rules, places searched, exceptions and behaviour proof |
| `conventions` | Each always-active fragment, consent state, configuration and hash |

The four choice states mean different things. **Installed** means present and verified as recorded. **Declined** means you refused that version or pin. **Removed** means it was present and is now gone. **Not yet proposed** means no choice has been made yet. That state is not a refusal.

The register is JSON with a schema version. Example:

```json
{
  "schema_version": 3,
  "migrated_from": null,
  "pre_v2_state": null,
  "pre_v3_state": null,
  "repository": "https://github.com/OWNER/REPO",
  "items": {
    "explain-clearly": {
      "state": "installed",
      "version": "1.0.0",
      "content_hash": "sha256:...",
      "installed_hash": "sha256:...",
      "modules": [],
      "choices": {},
      "updated_at": "2026-01-01"
    },
    "voice-note-inbox": {"state": "declined", "updated_at": "2026-01-01"}
  },
  "external_enhancers": {
    "wait-what": {
      "state": "installed",
      "level": 1,
      "origin": "https://github.com/OWNER/REPO",
      "path": "skills/example",
      "licence": "MIT",
      "pinned_ref": "v1.0.0",
      "alias": "wait_what",
      "invocation": "model",
      "adaptation": "visible, model-invocable, preventive standing rule",
      "verified_at": "2026-01-01",
      "verification": "visible in skill list; test invocation opened it",
      "updated_at": "2026-01-01"
    },
    "show-me": {
      "state": "declined",
      "level": 1,
      "origin": "https://github.com/OWNER/REPO",
      "path": "skills/example",
      "licence": "MIT",
      "pinned_ref": null,
      "updated_at": "2026-01-01"
    }
  },
  "companions": {
    "claudeharness": {
      "state": "installed",
      "origin": "https://github.com/OWNER/REPO",
      "path": "repository root",
      "licence": "Apache-2.0",
      "approved_pin": "0123456789abcdef0123456789abcdef01234567",
      "vendoring_path": "companions/claudeharness",
      "source_hashes": {"LICENSE": "sha256:...", "WORKFLOW.md": "sha256:...", "workflow/TOOLS.md": "sha256:...", "workflow/WRITE-AND-REVIEW.md": "sha256:...", "workflow/MAP-TO-SPEC.md": "sha256:...", "agents/README.md": "sha256:...", "agents/architect.md": "sha256:...", "agents/spec-reviewer.md": "sha256:...", "agents/implementation-plan-reviewer.md": "sha256:...", "agents/code-reviewer.md": "sha256:...", "docs/ENGINE.md": "sha256:...", "docs/INSTALL.md": "sha256:...", "docs/GLOSSARY.md": "sha256:...", "licenses.tsv": "sha256:..."},
      "verified_at": "2026-01-01",
      "verification": "vendored copy at the approved pin; named source documents hashed",
      "updated_at": "2026-01-01"
    },
    "orchestrationlab-plan-run": {
      "state": "declined",
      "origin": "https://github.com/OWNER/REPO",
      "path": "skills/example",
      "licence": "Apache-2.0",
      "approved_pin": "0123456789abcdef0123456789abcdef01234567",
      "updated_at": "2026-01-01"
    },
    "claudeskills": {
      "state": "declined",
      "origin": "https://github.com/OWNER/REPO",
      "path": "repository root",
      "licence": "Apache-2.0",
      "approved_pin": "0123456789abcdef0123456789abcdef01234567",
      "updated_at": "2026-01-01"
    }
  },
  "local_overrides": {
    "review-profiles-fresh-chat": {
      "state": "applied",
      "target": "local workflow adaptation text",
      "superseded_formulation": "review profiles run as subagents at gates",
      "replacement": "review profiles are briefs for a fresh-chat reviewer at gates; subagent briefs are pre-checks inside the unit only",
      "reason": "a subagent inherits the launching context and is not fresh eyes at a gate",
      "reapply_at": "every sync and companion pin change",
      "verified_at": "2026-01-01",
      "verification": "superseded formulation absent from the named local surfaces; simulated gate with a planted clause stopped as expected",
      "updated_at": "2026-01-01"
    }
  },
  "consumers": [
    {
      "rule": "No cap on themes, sentences or length in chat delivery",
      "introduced_by": "1.7.0",
      "superseded_formulations": ["at most three themes", "brief layer only"],
      "expected_consumer_kinds": ["scheduled job", "canonical prompt", "convention", "Space", "automation", "saved instruction"],
      "consumers": [
        {"kind": "scheduled job", "location": "local job name", "found": "at most three themes", "state": "updated", "exception_reason": null, "reason": null, "updated_at": "2026-01-01"},
        {"kind": "Space", "location": null, "found": null, "state": "unsearched", "exception_reason": null, "reason": "Spaces list not readable with available permissions", "updated_at": "2026-01-01"}
      ],
      "expected_kind_states": {"scheduled job": "searched", "canonical prompt": "searched", "convention": "searched", "Space": "unsearched", "automation": "searched", "saved instruction": "searched"},
      "gate": {"skill": "verify-codified-routine", "state": "installed", "outcome": "open: one unsearched consumer"},
      "proof": {"kind": "controlled run", "consumer": "local job name", "expected": "report delivered without a theme cap", "outcome": "passed", "side_effects": "none; dry run", "consent": "user confirmed the controlled run", "run_at": "2026-01-01"},
      "scan_state": "open",
      "opened_at": "2026-01-01",
      "closed_at": null,
      "updated_at": "2026-01-01"
    }
  ],
  "conventions": {
    "context-transparency": {
      "state": "installed",
      "fragment_hash": "sha256:...",
      "installed_fragment_hash": "sha256:...",
      "refused_fragment_hash": null,
      "rules_file": "AGENTS.md",
      "configuration": {
        "reporting": "on",
        "context_line_language": "user",
        "checkpoint_alarm_absolute_tokens": 200000,
        "yellow_percent_of_compaction_trigger": 70,
        "red_percent_of_compaction_trigger": 85,
        "quota_warning_percent": 85,
        "resume_default_policy": "announce-and-ask",
        "watchdog_poll_seconds": 60,
        "watchdog_max_poll_seconds": 86400,
        "watchdog_max_armed_hours": 168
      },
      "proposed_at": "2026-01-01",
      "updated_at": "2026-01-01"
    },
    "workflow-orchestration": {
      "state": "declined",
      "fragment_hash": "sha256:...",
      "installed_fragment_hash": null,
      "refused_fragment_hash": "sha256:...",
      "rules_file": null,
      "configuration": {},
      "proposed_at": "2026-01-01",
      "updated_at": "2026-01-01"
    }
  }
}
```

Schema version 2 added `external_enhancers` and `consumers`; schema version 3 adds `companions`, `local_overrides`, the `level` field on enhancer records and the second convention key. A version 1 or version 2 register is migrated at first read: a dated backup is kept beside the register, the missing objects are added, enhancer `level` is filled from the catalog declaration where the id matches and recorded as `null`, reported and never guessed, where it does not, and the migrated register is written back immediately as version 3 with top-level `migrated_from` naming the original version, `pre_v2_state: "unknown"` when migrating from version 1 and `pre_v3_state: "unknown"` when migrating from before version 3 (all three `null` in a register born at version 3), so an open scan, a declined enhancer or a declined companion from before the migration is never silently read as never proposed. Migration preserves what is already recorded and adds only what is missing: a `pre_v2_state` or `pre_v3_state` already present, `"unknown"` not yet asked or `"asked"`, is kept as it is and never reset, `migrated_from` keeps the oldest original version already recorded rather than the version migrated from this time, and an object already present, `companions` and `local_overrides` included, is kept with its records and never emptied. So a register migrated from version 1 to version 2 with `pre_v2_state: "unknown"` and then to version 3 before the question was asked still carries that unknown state, and the first sync still asks it instead of reading a pre-migration refusal as never proposed. The first sync after migration asks about the choices the old schema could not record, enhancer choices from before version 2, companion choices from before version 3 and any rule change since the last recorded version, and records the answers before closing, after which the corresponding `pre_v2_state` or `pre_v3_state` is recorded as `"asked"`; asking records choices already made before the migration, and a companion choice never made is then proposed in selective installation like any declared companion, each refusable on its own. A missing companion key means unknown, not never proposed, exactly while `pre_v3_state` is `"unknown"`; when `pre_v3_state` is `null`, as in a register born at version 3 where no migration question exists, or `"asked"` after the migration question, a missing key means never proposed, which stays distinct from a recorded `declined` and is proposed at the next selective installation or sync. An unknown schema version stops the sync. `external_enhancers` is keyed by enhancer id with exactly these fields when installed: `state` (`installed`, `declined` or `removed`), `level` (`1` or `2` from the catalog declaration, or `null` only for a migrated record whose id matches no declaration), `origin`, `path`, `licence`, `pinned_ref` (the approved tag or commit), `alias` (the registered platform alias, or the canonical name), `invocation` (`model` or `user`), `adaptation` (the confirmed local adaptation in plain words, or `none`), `verified_at`, `verification` (what was executed and its outcome), `updated_at` and, only after a refused update, `refused_pinned_ref`. A failed verification is a state, not an improvisation: the enhancer records `state: "installed"`, `invocation: "user"`, `adaptation: "failed: <what was attempted>"`, `verified_at` and the failed `verification` outcome, and the fallback governs until a later confirmed adaptation verifies. An adaptation is never claimed on a failed verification. Cross-field invariant: `adaptation: "none"` or a failed adaptation requires `invocation: "user"`; `invocation: "model"` requires a recorded confirmed adaptation and a passed verification. A refused enhancer update records `refused_pinned_ref` beside the installed fields, so the same version is not proposed again; a further version may be. Removal has two confirmations, the enhancer and its alias/standing rule: if the user confirms removing the enhancer but not the alias or rule, the state stays `installed` with the disagreement recorded in `verification`, never overwriting the confirmed `adaptation`, and nothing is removed silently; `removed` is recorded only when both are gone. A declined enhancer records exactly `state`, `level`, `origin`, `path`, `licence`, `pinned_ref` (the version declined, or `null`) and `updated_at`; a Level Two enhancer with no record was never proposed, which is not a refusal, and is proposed when a declared route first requires it. A removed enhancer records exactly `state`, `level`, `origin`, `path`, `licence`, `pinned_ref`, `alias`, `invocation`, `adaptation`, `verified_at`, `verification` and `updated_at` as history, with alias and standing rule already removed from the instance. `consumers` is a list of changed-rule entries, each with `rule`, `introduced_by`, `superseded_formulations`, `expected_consumer_kinds`, `expected_kind_states` (every expected kind mapped to `searched`, `none-found` or `unsearched`, so an expected kind cannot vanish), `consumers` (each with `kind`, `location` — `null` when the location is unknown — `found`, `state` — `updated`, `exception` or `unsearched` — `exception_reason`, `reason` (why unsearched or location unknown, else `null`) and `updated_at`), `gate` (`skill`, `state` — `installed` or `missing-declared` — and `outcome`), `proof` (`kind`, `consumer`, `expected`, `outcome`, `side_effects`, `consent` — the specific consent for side effects, or `"not required"` for a controlled or dry run without side effects — `run_at`, or `null` before the proof), `scan_state` (`open` or `closed`), `opened_at`, `closed_at` and `updated_at`.

`companions` is keyed by companion id with exactly these fields when installed: `state` (`installed`, `declined` or `removed`), `origin`, `path`, `licence`, `approved_pin` (the approved tag or commit the vendoring is pinned to), `vendoring_path` (the local path of the declared vendored copy, never a second canonical copy inside this package), `source_hashes` (an object whose keys are exactly that enumerated set of `source_documents` from `catalog.json`, relative to the companion path, and whose values are SHA-256 over the file bytes with line endings normalised to LF, written `sha256:` plus lowercase hexadecimal, at the approved pin), `verified_at`, `verification` (what was executed and its outcome) and `updated_at`, and, only after a refused update, `refused_approved_pin`, so the same pin is not proposed again and a further pin may be. A declined companion records exactly `state`, `origin`, `path`, `licence`, `approved_pin` (the pin declined, or `null`) and `updated_at`, and is proposed again only on material change; refusing the software-workflow companion leaves the heart complete for the essential, with the declared loss, and refusing the execution companion leaves the other execution forms governing, and refusing the document companion refuses none of its nine enhancers, each still installable alone from the origin at the same pin, with its generic fallback governing if that enhancer itself is refused. A removed companion records the installed fields as history, with the vendored copy removed only on confirmation. A companion with no record while `pre_v3_state` is `null` or `"asked"` was never proposed, which is not a refusal; while it is `"unknown"`, the missing record is unknown until the migration question records the earlier choice. The companion source documents are enumerated in `catalog.json` as `source_documents`, relative to each companion path; the keys of `source_hashes` are exactly that enumerated set, each value is SHA-256 over the file bytes with line endings normalised to LF, and no agent invents a different document set at install time. A missing, extra or differently named key is drift to report before closure, not a set to repair by guessing; if a later approved pin changes the enumerated set, added and removed documents are shown with that update choice. For a declined enhancer or companion, a newly approved pin whose change is not documentation-only is the material change that may propose it again once at the new pin; a documentation-only pin change does not reopen the refusal.

`local_overrides` is keyed by override id and records declared local corrections of a local formulation that would otherwise contradict an installed heart or a declared exception; it is personal configuration, never package content, and it never edits a companion source or weakens a gate, an approval or a review. An applied override records exactly `state` (`applied`, `declined` or `removed`), `target` (the local surface corrected, in plain words), `superseded_formulation`, `replacement`, `reason`, `reapply_at`, `verified_at`, `verification` (what was executed and its outcome) and `updated_at`. A declined override records exactly `state`, `target`, `superseded_formulation`, `replacement`, `reason` and `updated_at`, and the local formulation it would have corrected is declared as a known deviation wherever it governs, never silently absorbed. A removed override records the applied fields as history, with both the register entry and the local surface confirmed removed; removing only one side leaves the state `applied` with the disagreement recorded in `verification`. Every sync reapplies each applied override after the updates it confirms and re-verifies it before closing — the superseded formulation searched for in the named local surfaces, the replacement found governing, and a simulated gate with the expected outcome stated first where gate behaviour changes — so overrides are reapplied and re-verified at every sync and at every companion pin change on the changed delta. A failed reapplication is never claimed as applied: the failed verification is recorded, the heart rule governs in the meantime, and the sync stays open and named until the override is repaired, replaced by a recorded decision or removed. If a new companion pin removes the contradiction, the override is retired as `removed` with its history kept; if it changes the formulation, `superseded_formulation` is updated and the override is re-verified before it is claimed again.

States are installed, declined, removed and never proposed. The content hash is SHA-256 over each file's path and contents, each length-prefixed, in sorted order, excluding hidden files and caches; `build_skills.py` is the canonical implementation. Sync compares three hashes: catalog, register and the installed files. Catalog different from register means an update exists. Installed different from register means local modifications: they are shown, preserved by default, and never overwritten without explicit confirmation. A documentation-only change is reported as such and does not reopen a declined choice. An item missing from the catalog is reported as removed upstream and kept until you decide. A corrupt or unknown-schema register stops the sync with a plain report and a backup copy; nothing is guessed. Corrupt includes a register that does not parse, a `pre_v2_state` or `pre_v3_state` value other than `null`, `"unknown"` or `"asked"`, a missing `pre_v3_state` key in a schema version 3 register, a missing or wrongly typed `conventions`, `external_enhancers`, `companions`, `local_overrides` or `consumers` object, and a record field of the wrong type: an incomplete register is never read as never proposed, never asked or empty by default, and the stop is reported before any proposal is made from it. Backups live beside the register with a date, are kept for the last three changes, and rollback restores files, configuration and register together, then verifies with the item's test case. Repository identity is verified against the URL and the release tag or commit you approved; executable changes list new scripts, network hosts, downloads and permissions before approval.

The `conventions` object records conventions that are not catalog items. Its two current keys are `context-transparency` and `workflow-orchestration`, separate conventions with independent consent, refusal, configuration and hash: accepting, declining, removing or updating one never touches the other, and each state transition below applies per key. Each key carries exactly these fields: `state` (`installed`, `declined` or `removed`; a missing key means never proposed and not active), `fragment_hash` (the hash of the last upstream fragment the user considered, accepted or refused), `installed_fragment_hash` (the hash of the fragment text actually written in the rules file, or `null` when none is installed), `refused_fragment_hash` (the hash of the currently refused proposal, or `null`), `rules_file` (the local path of the instance rules file, recorded at install time), `configuration` (the choices below, `{}` when none were chosen), and `proposed_at` / `updated_at` dates. The configuration fields are `reporting` (`on`, `quiet` or `off`), `context_line_language`, `checkpoint_alarm_absolute_tokens`, `yellow_percent_of_compaction_trigger`, `red_percent_of_compaction_trigger`, `quota_warning_percent`, `resume_default_policy` (`automatic-approved-run`, `announce-and-ask` or `manual`, with announce-and-ask the general default and automatic recorded per run only inside an approved run shape), `watchdog_poll_seconds`, `watchdog_max_poll_seconds` and `watchdog_max_armed_hours` (local-check cadence in seconds, its maximum and maximum armed time, absolute ceilings of 86400 seconds and 168 hours that configuration may only lower; one watchdog per run is armed and verified before the work opens, only while a chain is open, with a single scheduled wake as reserve and manual-declared waiting when neither arms), each stating its form in its name. The `workflow-orchestration` configuration fields are `declaration_language` (the language of the route declaration, default the user's language), `question_form` (`hybrid`, chat explanation plus tappable honest combinations with voice and free text equal, or `text-only`), `preferred_rhythm` (`whole-frontier` or `one-at-a-time`, applied only when both question tools are legitimate; it never abolishes the interview rhythm where intent must be extracted) and `worker_chat_names` (the naming pattern for worker chats, default run sequence, unit and role front-loaded); every value has the general default shown in the fragment, the configuration lives in the register and in the written fragment's configuration lines, survives every sync outcome and never enters the package. The workflow-orchestration fragment as published is 2,403 characters in 13 lines, about 600 estimated tokens paid every turn, inside its declared budget guard of 2,600 characters and 16 lines; the guard is a signal to declare growth, never a cap, and no operative clause is shortened or weakened to fit it. Configuration recorded before the seconds keys existed carries the minute keys `watchdog_poll_minutes` and `watchdog_max_poll_minutes`; at install or sync the migration multiplies those values by 60 into `watchdog_poll_seconds` and `watchdog_max_poll_seconds` and then removes the minute keys, in the skill's local `config.json` and in the recorded convention configuration alike — old keys are migrated, never silently ignored, because ignoring them would lose a customised cadence without a word.

The fragment hash is canonical, the same definition for both conventions: SHA-256, written `sha256:` plus lowercase hex, over the UTF-8 bytes of the exact fragment text from the first character of its start marker, `<!-- context-transparency:start -->` or `<!-- workflow-orchestration:start -->`, through the last character of its end marker, markers included, with line endings normalised to LF and exactly one trailing LF after the end marker, and no other leading or trailing whitespace. The upstream `fragment_hash` is computed on the fragment as published, with its default configuration; `installed_fragment_hash` is computed the same way on the text actually written, after the recorded configuration is applied to its configuration lines, so the two differ exactly when the configuration differs from the defaults.

The destination is deterministic: the instance rules file the agent reads in every chat, `AGENTS.md` in the instance home unless the instance already keeps its standing rules in another single file the user designates. If no such file exists or more than one candidate exists, the installer asks once, writes only where the user confirms, never creates a second rules file silently, and records the chosen local path in `rules_file`; later syncs use the recorded path and ask again only if it has disappeared.

State transitions, each applied per convention key only on the user's confirmation and recorded before the sync ends; a transition on one key leaves the other key, its fragment and its recorded choice untouched:

- **Never proposed** (key absent): propose once at install or sync, showing exactly the fragment and the destination file. Until accepted, the convention is not active.
- **Installed**: write the fragment, with the chosen configuration applied, into `rules_file`; record `state: "installed"`, `fragment_hash` as the upstream hash, `installed_fragment_hash` as the hash of the text written, `refused_fragment_hash: null`, the configuration and the dates.
- **Declined**: write nothing; record `state: "declined"`, `fragment_hash` and `refused_fragment_hash` as the proposed hash, `installed_fragment_hash: null`, `rules_file: null` (no destination was written; a previously recorded path from an earlier installed state is kept only as history and is not written to), and the configuration as `{}` unless choices were made. The same fragment is never proposed again.
- **Update available**: the current upstream hash differs from `fragment_hash`. Show the fragment diff. A guide-only change does not change the fragment hash and proposes nothing.
- **Update accepted**: replace the fragment in `rules_file`, preserving the recorded configuration values (new settings take the fragment default and are recorded; settings the new fragment no longer has are reported and dropped from `configuration`); record `fragment_hash` as the new upstream hash, `installed_fragment_hash` as the hash of the text written, and `refused_fragment_hash: null`.
- **Update refused**: whatever the current state — installed, declined or removed — it stays as it is and nothing is written or deleted; record `fragment_hash` and `refused_fragment_hash` as the new upstream hash, leaving `state`, `installed_fragment_hash`, `rules_file` and `configuration` unchanged, so the refused update is not proposed again at every sync and only a further upstream change proposes again.
- **Removed**: on the user's request, delete the fragment, markers included, from `rules_file`; record `state: "removed"` and `installed_fragment_hash: null`, keep `fragment_hash` as the last considered hash so the same fragment is not immediately re-proposed, and keep `configuration` until the user asks to delete it. A later upstream change may propose it again, like a declined choice.
- **Locally edited**: the fragment found in `rules_file` hashes differently from `installed_fragment_hash`. Show the difference and offer merge, overwrite or keep-yours, as for items. Merge writes the merged fragment, preserving the recorded configuration, and records `installed_fragment_hash` as the hash of the merged text written and `fragment_hash` as the upstream hash merged from, with `refused_fragment_hash: null`. Overwrite lists exactly which local changes would be lost, backs them up, writes the upstream fragment with the recorded configuration applied, and records `fragment_hash` as that upstream hash, `installed_fragment_hash` as the hash of the text written, and `refused_fragment_hash: null`. Keep-yours writes nothing, records the local hash as `installed_fragment_hash`, and leaves `fragment_hash` at the last considered upstream hash, so a later upstream change is still proposed, with the local edit shown.
- **Configuration changed by asking**: rewrite the fragment's configuration lines in `rules_file`, and update `configuration` and `installed_fragment_hash`; `fragment_hash` does not move, because the upstream fragment did not change.

## Consumer scan: realignment is behaviour, not only parity

Parity answers one question: do the installed items match the released catalog? Realignment must answer a wider one: does the instance behave under the new rules? Between the two stand the operative consumers. A consumer is every place that applies a rule: a scheduled job, a canonical prompt, a convention in the instance rules, a Space, an automation, a saved instruction. A consumer can hold a copy of a superseded rule, and the copy nearest the task wins over the new rule. A theme cap removed from every skill survived in a scheduled job exactly this way, through complete parity checks.

When a sync changes a rule — a contract, a delivery shape, an ordering, a threshold — the sync is not complete until the consumer scan closes. The scan starts from a manifest, never from inference over the diff: the pull request and the release that change a rule list, per changed rule, the rule in plain words, the superseded formulations and their close variants to search for, and the consumer kinds expected to carry it. Whoever synchronises copies that manifest into the register entry before searching. For the workflow-orchestration rule change, the manifest is the changed-rule manifest in [workflow orchestration](workflow-orchestration.md#changed-rule-manifest); copy each row into one register `consumers` entry and set `introduced_by` to the catalog version introducing it in that sync.

In plain words, the scan moves like this:

| Step | Question it answers |
| --- | --- |
| Manifest | Which rule changed, and what old wording should disappear? |
| Discover | Where could that old rule still live? |
| Search | Which places still carry it, even in other words? |
| Decide | Update each place, or keep it as your declared exception? |
| Prove | Does one real or controlled run now follow the new rule? |
| Close | Is every expected kind searched, with no unsearched consumer left? |

1. **Discover the consumers.** Enumerate the operative surfaces from the instance itself, kind by kind: the scheduled-jobs list, the Spaces list, the canonical prompts and saved instructions on disk, the instance rules and conventions file, the automations and their configurations, and the installed skills. Each enumeration uses the access the instance exposes; a kind that cannot be enumerated, or a consumer that cannot be read with the available permissions, is recorded as `unsearched` with the reason, never assumed clean and never silently skipped.
2. **Register per rule.** The local register records, under `consumers`, one entry per changed rule with the schema above: manifest, consumers found with kind, location and formulation found, each consumer's state, the proof, and `scan_state`. The register is personal data, like the rest of it; locations and formulations never enter the repository.
3. **Search for superseded formulations.** Search every discovered consumer for the manifest's old wording and variants, and for the semantic equivalent in other words: a cap, threshold or ordering can survive reworded. A search that only reads installed items is not a scan.
4. **Update or declare the exception.** Each superseded formulation is shown to the user, old beside new. It is updated to the new rule, or kept as a declared exception with its reason, only as the user confirms. Silence is not an exception. A consumer the user cannot evaluate is explained before any change, under the output contract.
5. **Prove the behaviour.** This behavioural proof is one run that exercises the changed rule through a consumer that carried the old formulation, with the expected outcome stated before and the result recorded in `proof`. Where no consumer carried the old formulation, or every consumer that carried it is a declared exception keeping it, the proof runs through one registered non-exception consumer of the rule, or a controlled fixture consumer built for the proof, and says which; an exception consumer never proves the new behaviour it was excepted from. Where a real run would cause side effects — sending a message, changing external state — the proof is a controlled or dry run with the same decision path, or a real run only with the user's specific consent for those side effects, recorded in `proof.consent`. Parity of installed files is necessary and no longer sufficient.
6. **Gate it.** The verify-codified-routine audit is the gate of this step when that skill is installed: rules as contract, wide analysis across consumers, proposal before change, confirmation, end-to-end verification of the real output. Without it, the steps above are the minimum and the missing gate is declared.

Closure is a state, not a feeling. `scan_state` becomes `closed` only when every expected consumer kind is reconciled in `expected_kind_states` as `searched` or `none-found` — an expected kind omitted or `unsearched` keeps the scan open, and zero discovered consumers closes nothing by itself — every discovered consumer is `updated` or `exception`, no consumer is `unsearched`, the gate outcome is recorded and favourable — an open or failed gate outcome keeps the scan open — and the proof outcome is recorded as passed. A manifest with empty `expected_consumer_kinds` or empty `superseded_formulations` is incomplete and closes nothing: the incompleteness is declared and the scan stays open. In `expected_kind_states`, `searched` means the kind was enumerated and its consumers searched, `none-found` means enumeration found no consumer of that kind; `none-found` beside a registered consumer of that kind is a contradiction and keeps the scan open until corrected. Consumer kinds are the closed set: scheduled job, canonical prompt, convention, Space, automation, saved instruction, installed skill. A scan with unsearched consumers, or with every consumer an exception and no proof, stays `open` and is named as open at every sync until it closes; naming unsearched consumers never closes it. A later sync that changes the same rule reopens the entry (`scan_state` back to `open`, `closed_at` cleared); a sync that changes no rule does not rescan, and says so.

## Customisation and updates

Installed items are yours to modify. At sync time, an item with both an upstream update and local modifications offers three choices: merge, with conflicts shown one by one; overwrite, after listing exactly which local changes would be lost and backing them up; keep yours, recorded as a declined update until the upstream content changes materially. No outcome is applied silently, and configuration and codified style survive every outcome unless you explicitly delete them.

The ready prompt above is generated from this protocol: it must name the three-hash comparison, local modifications, merge, overwrite and keep-yours, conflicts one by one, what overwrite would lose, documentation-only changes, removed or renamed items, corrupt register stop, three dated backups, and executable review including agent instructions. The register also records the refused update hash, local path, configuration and style locations, module states, and the upstream base reference (tag or commit) that makes a three-way merge possible. Pin installation to the release tag or commit the user approved, never to a moving branch without saying so.

Register fields per item, all recorded at install and every sync: local path, installed upstream hash, current local hash, refused upstream hash, module states (skill, Space, automation), configuration and learned-style locations, data and backup locations, configuration schema version, and the upstream base reference (tag or commit) for three-way merges. A documentation-only change is one touching only README or docs files; anything else is material and may reopen a refused choice.
