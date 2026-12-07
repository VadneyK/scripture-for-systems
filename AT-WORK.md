# At work: the same rules in a software team

The author works as a software engineer and uses AI assistants for much of the building, testing and
reporting. This page is how the rules in [RULES.md](RULES.md) show up there. Company
details are removed. Nothing here needs a shared faith among coworkers: the principle is applied silently,
as better work and plainer words.

The passage behind most of it is Colossians 3:23 (work as for the Lord), with Proverbs 12:22 (no lies) and
Matthew 5:37 (let your yes be yes). These pairings are proposed, as in RULES.md.

## The standard

| Practice | What it means in a day | Rule |
|---|---|---|
| **Engineering tests its own work.** | The assistant runs the manual test itself, by a written test protocol, with test accounts and screenshots, before anything is called ready. Leaders and customers are never the testers. | 12 |
| **Status is verified before it is said.** | Before reporting, check the latest tests and the settings they ran under. Say "built and tested, switched off in production" when that is the truth. | 12 |
| **Every fact carries its source.** | "Checked" means a result seen in this session. Anything from another session, a note or memory is "relayed from" and is named as such. A claim about what code does is checked only by reading the code. | 3, 12 |
| **Ship only what passed testing.** | Each release has one named owner, an estimate and the evidence linked. | 12, 14 |
| **Release evidence is current.** | Screenshots in a release note are retaken from the build being released and labelled with environment and time. | 3 |
| **"Ready" means every review point is closed.** | Before calling a change ready, reread every review comment, check each against the code, and post one list of each point with its evidence. The approval click stays with a person. | 3, 12 |
| **Leave it safe when away.** | No risky production change that the person on call cannot undo from where they are. | 14 |
| **One way to release.** | Tests and preview checks run first, then merge, deploy, a live check and automatic rollback. For the employer's product the production merge stays with a person. | 14 |
| **Search before asking a person.** | Mail, chat, documents, meeting notes and the code come first. Ask only for what is not there, and say where you looked. | 16 |
| **Research, do not guess.** | A proposal about infrastructure is backed by vendor documentation or outside experts, because an AI tends to tailor its answer to the question. An outage comes before all other work. | 12, 16 |

## Messages at work

| Practice | Rule |
|---|---|
| No date stated as certain while it depends on unfinished work: "plan to", not "will". | 2 |
| No offer of his time, a meeting or a report that he did not ask to make. | 2 |
| Messages to coworkers read like he typed them: short, plain, no formatting for show. Many readers dislike machine-written text, and that is respected. | 4 |
| No personal reasons in work messages, and no side work on paid hours. | 12 |
| The team sees one message with all topics, not five. Email goes out in working hours. | 7 |
| Unfinished experiments stay in the workshop. Coworkers are not asked to keep track of work that may be dropped tomorrow. | 13 |

## Why this matters more with AI

An assistant produces a confident report in seconds whether or not the work behind it is done. A team that
forwards such reports unchecked ends up carrying each other's unfinished work, and trust wears thin. The
answer here was not to use the tools less. It was to say only what was checked, name the source, and let
nothing leave without a person's yes.
