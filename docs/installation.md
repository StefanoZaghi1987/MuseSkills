# Installation and selective sync

You do not install everything. You choose item by item, at first install and at every later synchronisation: add this, remove that, update the other, leave the rest as it is. Nothing updates or disappears silently.

The prompt below is a **reusable tool**, not a one-time installer. Paste it again whenever you want: it checks what you already installed, what is new, what changed and what could be updated, explains each item and how it is used so you can judge whether it serves you, and lets you add tools, remove them, update them or revise their configuration. First use installs; every later use synchronises.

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
Before applying anything, verify this is the repository I named, review any
executable content you are about to install, check prerequisites, and keep a
backup of the current state so every change can be rolled back. Apply only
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
chiedendomi prima di ogni download.
Prima di applicare qualsiasi cosa, verifica che sia il repository che ho indicato,
rivedi ogni contenuto eseguibile che stai per installare, controlla i prerequisiti
e conserva un backup dello stato attuale, così ogni cambiamento è reversibile.
Applica solo ciò che confermo, e chiedimi separatamente prima di cancellare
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
- **`enhanced_by`** names items that make this item better without being required by it, for example a shared method skill. In selective install the enhancer is proposed together with the item, never installed silently and never required: declining it leaves the item fully working on its own core. In sync it is treated as its own item with its own choices, and removing it later does not break the item it enhanced. `depends_on` is the opposite relation: a real requirement, installed or the item does not work.
- **Versions before the first release tag** stay at the planned release version while contents change; the content hash is what sync compares, so a change is detected and proposed even when the version number does not move. Version numbers start moving at the release tag.
- **The local install register** lives in your instance at a fixed place, `musesskills/install-register.json` in your Muse workspace, never in the repository. Its schema: repository URL, and per item the id, installed version, content hash, modules, configuration choices and declined choices, with dates. A fixed place and schema mean a later chat, or a new instance with the register restored, finds the same state instead of proposing everything again. The register reveals your tools and choices: treat it as personal data.
- **Synchronisation** compares the two and presents the choices. Applying a choice updates the register. Declining leaves everything untouched and is remembered as a choice, not treated as an error.

## Modules and dependencies

Every skill works alone in chat. A Space template adds a persistent surface; an automation recipe adds scheduled background work. Modules declare the skill they depend on: choosing a module proposes its skill, removing a skill warns about its modules. Removing an item removes the skill and, only if you confirm, its Space and automation. Configuration and personal data stay until you explicitly ask to delete them, so reinstalling later finds your choices again.

## Data levels, in one paragraph

Each item declares every data field it could use as necessary, optional or never requested, and works with zero data, partial data and complete data. The installation prompt asks only the minimum configuration for the items you chose and explains what each answer changes. You can share less and still use the tool, with reduced functions declared in advance.

## Manual installation

Release archives are built by `build_skills.py` and attached to GitHub Releases, one zip per catalog item: skills, Space templates and automation recipes. Manual installation means giving the archive, or this repository, to your Muse and asking it to install the items you name. The prompt above is the supported path, because it also creates the local register that selective sync needs.

## Register schema and sync protocol

The register is JSON with a schema version. Example:

```json
{
  "schema_version": 1,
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
  }
}
```

States are installed, declined, removed and never proposed. The content hash is SHA-256 over each file's path and contents, each length-prefixed, in sorted order, excluding hidden files and caches; `build_skills.py` is the canonical implementation. Sync compares three hashes: catalog, register and the installed files. Catalog different from register means an update exists. Installed different from register means local modifications: they are shown, preserved by default, and never overwritten without explicit confirmation. A documentation-only change is reported as such and does not reopen a declined choice. An item missing from the catalog is reported as removed upstream and kept until you decide. A corrupt or unknown-schema register stops the sync with a plain report and a backup copy; nothing is guessed. Backups live beside the register with a date, are kept for the last three changes, and rollback restores files, configuration and register together, then verifies with the item's test case. Repository identity is verified against the URL and the release tag or commit you approved; executable changes list new scripts, network hosts, downloads and permissions before approval.

## Customisation and updates

Installed items are yours to modify. At sync time, an item with both an upstream update and local modifications offers three choices: merge, with conflicts shown one by one; overwrite, after listing exactly which local changes would be lost and backing them up; keep yours, recorded as a declined update until the upstream content changes materially. No outcome is applied silently, and configuration and codified style survive every outcome unless you explicitly delete them.

The ready prompt above is generated from this protocol: it must name the three-hash comparison, local modifications, merge, overwrite and keep-yours, conflicts one by one, what overwrite would lose, documentation-only changes, removed or renamed items, corrupt register stop, three dated backups, and executable review including agent instructions. The register also records the refused update hash, local path, configuration and style locations, module states, and the upstream base reference (tag or commit) that makes a three-way merge possible. Pin installation to the release tag or commit the user approved, never to a moving branch without saying so.

Register fields per item, all recorded at install and every sync: local path, installed upstream hash, current local hash, refused upstream hash, module states (skill, Space, automation), configuration and learned-style locations, data and backup locations, configuration schema version, and the upstream base reference (tag or commit) for three-way merges. A documentation-only change is one touching only README or docs files; anything else is material and may reopen a refused choice.
