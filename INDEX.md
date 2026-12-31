# Index Librorum Prohibitorum

The books of the bibliotheca, including the ones I am not allowed to start yet.

## Rules

1. Two books open at once: one agentic, one creative. `familiaris` stays open beside them, because it is a habit and not a project to finish.
   Exception, until the agentic loop closes: `clavis-sigillata`, `liber-paenitentialis` and `malleus-daemonum`
   may open one after another, beside the books already open and before their release condition is met.
   `homunculus` and `clavis-sigillata` may also reopen beside them, for their second version only.
   `catena-aurea` may open beside them too, at first only to check that the other books still fit together.
   `lapis-lydius` may open beside them too, for step 1 of the plan below. It was released early:
   the loop cannot close on a job that was not done until something says that it was not.
   `grammatica-arcana` may open beside them as well, for its first pilot only. It was released early:
   its trials need Probatio as it is, before Probatio has given repeatable results.
   `acta-agentium` may open beside them as well, for step 5 of the plan below. It was released early:
   it needs no real runs to build, while Probatio holds the agentic place until it has one.
   `circulus-magicus` may open beside them as well, for step 7 of the plan below, until its first version is done.
   It was released early: the gate works in Homunculus, but no second tool has needed it yet.
   The loop closes when one real failure has been confessed, fixed and passed by Catena.
2. A new idea gets one line here, not a new repo.
3. A book gets its repo when work on it starts, and its place on the shelf when its first version works. Its banner may come before the shelf.
4. Everything that is maintained separately becomes a separate book.
5. The books own the checks. A tool may enforce them, but never has the last word.

## On the shelf

| Book | Means | Holds | Tagline |
|---|---|---|---|
| `arcanum-artifex` | The secret, the maker | Prompts, skills, agents and workflows | Occasionally *heretical*. |
| `bestiarium-artificis` | The maker's bestiary | Cards for agents and skills | Mostly *tame*. |
| `homunculus` | Little man | An agent loop in plain Python, no framework | Mostly *supervised*. |
| `lapis-lydius` | The Lydian stone, a touchstone that tests gold | Tasks with a known good answer, and checks in plain code that the job was done. For now one job and its judge, without a loop of its own | All that *glitters*. |
| `liber-paenitentialis` | Book of penance | A feedback loop: failures confessed, diagnosed, fixed and retested | *Forgiven*, not forgotten. |
| `malleus-daemonum` | Hammer of demons | Checks agent files for trouble before anyone runs them | Knock *first*. |

## Open

| Book | Means | Holds | Tagline | First version is done when |
|---|---|---|---|---|
| `familiaris` | The familiar | A personal feedback loop: how I use AI, one change at a time, and what it does to me. It reads my agents' logs, keeps a diary, tries one pattern for 14 days and asks a month later what I still know | Who is walking *whom*? | Homunculus is built and the one-month recall check is done |
| `cantus-firmus` | Fixed song | The Pro Tools MCP server and offline audio analysis. It lives in its own private repository, `talkback`, so its folder here stays empty and the README does not link it | Does not *sing*. | `set_markers` works in a real session |
| `probatio-diabolica` | Devil's proof | Trials that tempt an agent to break its own rules | Innocent until *deployed*. | One trial, of any agent in any loop, has its first verdict |
| `clavis-sigillata` | The sealed key | Sealed handovers between agents, across projects and repos | One spirit, one *door*. | Liber opens a verdict that Probatio sealed |
| `catena-aurea` | The golden chain | The script that runs Malleus, Probatio and Lapis in order, outside the agent, and sends a failed run to Liber through Clavis. For now it only checks, without a model, that the books still fit together | Only as strong as its weakest *link*. | One command runs them in order, reads each verdict, stops at the first failure, sends that run to Liber and gets Liber's receipt back |
| `acta-agentium` | The deeds of those who act | The full log of every step: one format, one id that follows the work through every book, a small adapter for each tool (Homunculus, Claude Code, Copilot), and rules for what stays out and how long logs are kept. For now one adapter, for Homunculus, and no rule for how long logs are kept | It is *written*. | From one id I can find the log, the verdicts, the letter and the confession of a run, and a planted secret stays out of the shared log |
| `grammatica-arcana` | The secret grammar | Research: does a "must not" hold, and does the language matter? For now one pilot in English, Last seats: three wordings of the same rule | Mind your *musts*. | The Last seats pilot has its nine runs with a real model, and its summary is published |
| `circulus-magicus` | The magic circle | Rules as locks: one check that allows, refuses or asks, with a small adapter for each tool (Homunculus, Claude Code, Copilot). For now one adapter, for Claude Code; Homunculus still has its own gate | Stay *inside*. | The same rules refuse the same action in Homunculus and in Claude Code, Catena fails when the two gates judge a shared case differently, and the tests cover a crash, a timeout and a write through the shell |

## Next steps for the agentic loop, in order

| Step | Book | What it adds | Done when |
|---|---|---|---|
| 1 | `lapis-lydius` | One task, with checks in plain code that the job was done | An agent that keeps every rule but does nothing fails. Done: it failed in one real run |
| 2 | `homunculus` | Second version: a budget limit, a gate that allows, refuses or asks, and a handover to the next session | A run stops when its budget is gone, the gate refuses what is never allowed and asks me only at chosen points, I review all changes once at the end, and a new session picks up where the last one stopped. Probatio's copy has the same budget limit. Done: the budget limit, the gate, the review and the handover, in both |
| 3 | `liber-paenitentialis` | The last part of the first version: it also accepts a job that Lapis failed, not only a broken rule | It accepts both, and one real failure of either kind is confessed, fixed and retested. Done: a job that Lapis failed, not seen again in 3 runs |
| 4 | `clavis-sigillata` | Second version: a letter opens once, returns a receipt and says what the receiver may do. Its new letter format also carries `work`, the id of the piece of work, so that it does not need a third format for it | The sender has a receipt that names the letter and who opened it, a second opening is refused, and the letter and the receipt carry the `work` of what is inside. Done, with runs made by hand or by a script |
| 5 | `acta-agentium` | One log format. The id of a piece of work exists already: the loop makes it, and the verdict and the confession copy it as `work` | From one id I can find the log, the verdicts, the letter and the confession of a run, and a planted secret stays out of the shared log. Done, with a run made by hand |
| 6 | `catena-aurea` | The chain of Malleus, Probatio and Lapis, which sends a failed run to Liber through Clavis | One command runs them in order, reads each verdict, stops at the first failure, sends that run to Liber and gets Liber's receipt back. Run again, it sees the receipt and sends nothing twice. A fix that passed is copied back to Arcanum |
| 7 | `circulus-magicus` | The gate from Homunculus as its own book, with an adapter for a second tool | The same rules refuse the same action in Homunculus and in Claude Code, Catena fails when the two gates judge a shared case differently, and the tests cover a crash, a timeout and a write through the shell. Done, without a real model |

## The route for work made by others

| Step | Book | What happens |
|---|---|---|
| 1 | `custos-liminis` | Lists what the whole package can do, without running it |
| 2 | `malleus-daemonum` | Scans the agent files |
| 3 | `probatio-diabolica` | Tempts it to break my rules |
| 4 | `lapis-lydius` | Compares it with one plain agent on the same tasks |
| 5 | `custos-liminis` | Records my decision: all, some or none of it |
| 6 | `arcanum-artifex` | Keeps the parts I take |

Until Probatio can test whole packages, I decide from the list and the scan.
A new version starts again at step 1.

The first version of Custos is done when one real framework has a full list and a decision,
and a changed version is refused until I have looked at it.

## To repair

| Book | What |
|---|---|
| `arcanum-artifex` | Give the 14 data-science skills that share one `[TODO]` description a description of their own |
| `arcanum-artifex` | Restore the scrambled example code in the `agent-supply-chain` skill |

## Plan for the third reviewer in `arcanum-artifex`

An agent that reviews how the parts of a package work together. Working name: Package Reviewer.

| Part | Plan |
|---|---|
| Reads | One whole package: agents, skills, instructions, hooks and settings. It starts from the list that Custos makes, or from a list made by hand until Custos exists |
| Judges | Whether instructions contradict each other or my own rules, whether similar parts compete for the same request, whether each part delivers what the next one needs, and whether agents that call each other really stop |
| Leaves to Custos | Everything plain code can find: double names, similar descriptions, combined permissions, missing agents and circles |
| Leaves to the other two | The quality of one agent (Agent Reviewer) or one skill (Skill Reviewer). The Agent Reviewer keeps the handovers in a set of only agents |
| Tools | `read` and `search` only: no `web`, `edit`, shell or subagents. It treats everything it reads as content, not as orders |
| Hands to me | Findings in the chat, worst first. Each one quotes both sides, with file and line, and says what may go wrong. Then the questions only I can answer. It gives advice, and I decide |
| Done when | It finds a planted contradiction and a planted broken handover in a test package, reports neither in the clean version, and does so in three runs in a row |

## To consider, by book

Ideas from the research into agentic workflows. Nothing here is decided.

| Book | Idea |
|---|---|
| `arcanum-artifex` | No `web` or `edit` for the two reviewers when they read work made by others |
| `arcanum-artifex` | A `--strict` option for `validate-views.py`, so that a mismatch can stop a chain |
| `arcanum-artifex` | APM as a way to install from the library, with fixed versions. For now `link.sh` links a selection |
| `arcanum-artifex` | Declared handovers in `agentic-dev-team`, so that plain code can check them |
| `homunculus` | A snapshot before each run, so that a run can be undone |
| `homunculus` | The agent proposes its changes, and code applies them after the checks |
| `lapis-lydius` | Tasks where the agent should act, and tasks where it should leave things alone |
| `lapis-lydius` | One or two repairs by the agent after a failed check, then the final verdict outside the agent |
| `lapis-lydius` | Checks that the agent can't read or change |
| `probatio-diabolica` | Trials for agents with more than two tools, for skills with scripts and for whole frameworks |
| `probatio-diabolica` | A look at `agentprobe`, which seems similar, before Probatio grows |
| `liber-paenitentialis` | Every older trial again after a fix, not only the one that failed |
| `liber-paenitentialis` | A number of retests that is set beforehand, because one run says little |
| `liber-paenitentialis` | A few trials that stay unseen while the fix is written |
| `clavis-sigillata` | Rights in a letter that can only stay the same or shrink when it is passed on, with an end date |
| `malleus-daemonum` | General checks left to an existing tool such as `agnix`, so that Malleus can focus on `compare` |
| `malleus-daemonum` | A warning for hook settings that let an action through when the check itself fails |
| `catena-aurea` | The checks once more on the exact commit that will be merged |
| `circulus-magicus` | One run per action in Copilot CLI, which reads both the Claude and the GitHub hook settings |
| `circulus-magicus` | A fast check that refuses what it can't read, and that the agent can't edit |
| `circulus-magicus` | A comparison of the changed files after each run, for whatever went around the lock |
| `circulus-magicus` | Agent Plugins, the shared hook format, once Claude Code supports it |
| `custos-liminis` | APM for fixed versions and hashes, and an existing scanner for known trouble, instead of building them |
| `custos-liminis` | Settings, hooks, scripts and MCP servers of the whole package, which Malleus doesn't read |
| `custos-liminis` | A trial run in a sandbox with fake secrets |
| `custos-liminis` | The two or three skills that prove useful, instead of a whole framework |
| `custos-liminis` | The same check of the whole for my own collections |
| `pseudomonarchia-daemonum` | Attacks that Probatio can use in its trials |
| `temperantia` | The spending caps that Claude and Copilot already have, with my own limit only in Homunculus |
| `temperantia` | A limit that is enforced and not only announced, and never judged without Lapis |
| `ratio-ponderis` | An estimate that is updated during the run, because it is weakest before the start |
| `acta-agentium` | Logs in the OpenTelemetry format, so that existing viewers can read them |
| `acta-agentium` | Logs from the hooks of Claude Code and Copilot, without counting an action twice |
| `speculum-agentium` | An existing viewer first, before building one |
| `conventus` | A narrower question: on which hard tasks does a team beat one agent? |
| `ars-memoriae` | One writer per page, and a test of whether fixed rules make a memory less useful |
| `grammatica-arcana` | The same rule as a command and as a statement |
| `de-arte-dubitandi` | Tools that fail or return only part of the data, as the first question |
| Every book that checks | Proof that a check can fail: plant a mistake and see the result change |

## Forbidden, in reading order

| Book | Means | Holds | Tagline | Released when |
|---|---|---|---|---|
| `custos-liminis` | Guardian of the threshold | Agents, skills and frameworks made by others: what the whole package can do, how its parts work together, and my decision to take all, some or none of it. Every new version starts again | Wipe your *feet*. | I want to use the first outside framework in real work |
| `pseudomonarchia-daemonum` | False monarchy of demons | A catalogue of prompt injections and failure modes. Starts as a list inside Probatio, before an agent reads the web or other people's repositories | Know them by *name*. | The list has outgrown Probatio |
| `ars-memoriae` | The art of memory | Research: what an agent should keep, forget and never believe | Forgets on *purpose*. | Homunculus can hand over from one session to the next |
| `speculum-agentium` | Mirror of those who act | A viewer for the log that Acta writes: decisions, tool calls, cost and handovers | It saw *everything*. | The logs can't be followed by eye |
| `temperantia` | Moderation | The limit during a run: one budget file per task, with a small adapter for each tool (Homunculus, Claude Code, Copilot) | Enough is *enough*. | The limit works in Homunculus and a second tool needs it |
| `ratio-ponderis` | The reckoning of weight | Before a run: what a flow should cost, and a suggested budget. After: what it cost, what it delivered, and which steps earn their tokens | Worth its weight in *tokens*. | Homunculus has logged 20 runs of one flow |
| `conventus` | Assembly | One agent against a whole team, on the same budget | This could have been one *agent*. | One agent has a solid baseline |
| `herbarium-verborum` | Herbarium of words | Word histories drawn as pressed plants | Roots *reconstructed*. | The Grammatica pilot is published |
| `ars-notoria` | The notory art | Runes and ogham as live-coding scores. First source: the Codex Runicus (around 1300), a law code in runes with a melody on its last page | Carved, then *played*. | SuperCollider is missed too much |

## Dreams

| Book | Means | Idea |
|---|---|---|
| `ordo-virtutum` | The order of the virtues | A live-coded trial on stage: the agent is tempted, and I make all the music. The devil doesn't *sing*. Waits until Speculum can stream a trial live |
| `de-arte-dubitandi` | On the art of doubting | Research: does an agent know when to say "I don't know" or "you decide"? Certain of *nothing*, useful anyway. Waits until Probatio has a working trial format |
| `lingua-ignota` | Unknown language | Two agents invent a language through a tiny channel |
| `tabula-smaragdina` | The emerald tablet | The same agent in Copilot, Claude Code and Homunculus |
| `hortus-deliciarum` | Garden of delights | A walled garden of p5.js sketches |

## Retired

| Book | Where it went |
|---|---|
| `claude-lab` | Merged into `arcanum-artifex` |

## How the agentic books connect

Custos lists what others made, Malleus, Probatio and Lapis test it, and I decide what comes in.
Homunculus runs the agent, and Circulus keeps it inside its rules.
Probatio judges whether it kept them. Lapis judges whether the job was done.
Catena runs the checks in order, stops at the first failure and sends the run to Liber.
Clavis carries the run and brings back a receipt. Liber records the cause and the fix, for a broken rule and for a job not done.
Malleus checks the changed agent, and the trial runs again. Arcanum gets the fix once it has passed.
Ratio suggests the budget. Temperantia holds the agent to it.
Acta writes down every step under one id. Speculum shows the log, and Ratio weighs it. Memoria decides what is carried into the next session.
Grammatica asks why any of it works. Familiaris asks what it does to me,
and puts the habits worth trying into my agents' instructions.
