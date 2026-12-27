# JetBrains Air checklist — one real cloud task for Skyline Scout

> Purpose: close the one honest gap in `JETBRAINS_AI.md` ("JetBrains Air
> was not used") with **one small, real, verifiable Air cloud task**,
> run by the entrant personally.
>
> **Status update (2026-12-27): task 1 below was executed by the
> entrant** — Air cloud task (Junie) reviewed the Operator profiler,
> added 5 edge-case tests (76 -> 81), no production bug found,
> PR #1 merged. Reviewers judged that test-only PR as token effort,
> so **task 2 at the end of this file is the next Air run**: a
> substantive production feature, not tests only. The step-by-step
> below still applies; GitHub connection is already set up
> (only `skyline-scout` selected), so start at "Run the task".
> Deadline context: Cloud9 x JetBrains hackathon, 2027-01-13 03:00
> Beijing time. Budget **~35–60 minutes** total, do it in one sitting
> (the cloud environment is suspended after 75 min idle and archived
> after 24 h, so capture evidence the same session).
>
> 目的：由你本人跑一次真实的 Air 云端小任务，补上 Bonus 证据。
> 全程约 35–60 分钟，一次做完；证据当场留存。

## What Air is (verified from official docs, Dec 2026)

- JetBrains Air is JetBrains' system for running AI coding agents
  (Junie, Claude Agent, Codex, GitHub Copilot, Google Antigravity in
  the cloud). A **cloud task** runs the agent in a remote,
  per-task cloud environment (its own VM/container) instead of on
  your machine; you start and follow it in the browser at
  <https://air.jetbrains.cloud>, from Air in IDEs, or the mobile app.
  The browser task view ("Air editor") shows chat, files, diff and a
  terminal.
- Air does **not** use your local checkout. It clones the repository
  from GitHub/GitLab through a connection you authorize, works on a
  **separate task branch**, and **commits + pushes that branch to
  GitHub after every agent turn** — automatically, before you review.
  You then review and open a pull request from the task branch.
  Uncommitted or unpushed local changes are invisible to Air.
- Cloud agents always run on the **JetBrains AI** provider and spend
  **AI credits** from your subscription (no API key to bring).
  1 credit = USD 1 of usage; AI Ultimate includes 35 credits / 30 days.

## License check — you should already qualify, no purchase

Per "Get access to Air" (official docs, last modified 2026-12-22),
an **individual user** (no organization needed) can run cloud tasks
with any of: JetBrains AI Pro, **JetBrains AI Ultimate**, **All
Products Pack** (includes AI Pro), or dotUltimate. AI Free does
**not** qualify. You redeemed All Products Pack + AI Ultimate on
2026-12-26, so on paper you qualify twice over, in your **personal
workspace**.

Individual limits (not a problem for one small task): 10 h/day and
50 h/week cloud time on Small VMs, max 5 environments at once,
Small/Medium VM only, internet limited to trusted domains.

**Unverified / honest caveats**

- Whether hackathon-redeemed licenses count as a "paid personal
  license" for cloud tasks is **not stated** in the docs I could
  read. (JetBrains' pricing page notes AI credits are excluded from
  *complimentary student/teacher/open-source* All Products Packs;
  your separate AI Ultimate redemption is the stronger claim.)
  If Air shows **"Contact support for details"** or offers only
  "create an organization", **stop** — do not buy anything and do
  not create a billed organization. Screenshot it and report back;
  that screenshot itself is honest evidence of trying.
- Older JetBrains material (Oct–early Dec 2026) described cloud
  tasks as organization-only; the 2026-12-22 licensing page says
  individuals with the licenses above can run them. The newer page
  is presumably current, but the UI you see is the ground truth.
- Exact AI-credit cost of one task is **not published** (depends on
  agent/model/turns). Expect a small number of credits for the task
  below; note the balance before/after if Air shows it.
- The exact GitHub App permission list is **not enumerated** in the
  official Air docs (GitLab scopes are; GitHub's are not). You must
  read them on GitHub's install screen (step 6) — expect at minimum
  repository contents + pull-request write, since Air pushes a task
  branch and can open PRs.
- Whether the default cloud environment image includes Python 3 is
  **not documented** in the pages checked. The task prompt below
  makes the agent report `python3 --version` first; Skyline Scout
  has zero dependencies, so no environment configuration, secrets
  or installs should be needed if Python 3 exists.

## The one task to run (why this one)

Junie CLI already did six rounds (holdout, cross-team comparison,
corpus, expansion tools, docs checker, replay core). The Operator
profiler — core to the submission — has not had a dedicated review
round. So the Air task is:

**Review `operator_profile` / `operator_profiles_by_player` in
`analysis.py`, add edge-case tests, fix only real bugs, run the
full suite.** Small, pure-logic, testable in the cloud, and the
result (task branch + PR + test count change) is judge-verifiable.

Paste this prompt verbatim into the Air task:

```text
Review the Operator profiling code in this repository and add tests.
Scope: only analysis.py (functions operator_profile and
operator_profiles_by_player) and tests/test_analysis.py. Do not
change any other file, do not add dependencies, do not change
headline numbers, labels, or bucket definitions unless you find a
real bug — and if you do, explain it in your final summary.

First report `python3 --version` and run the existing suite:
`python3 -m unittest discover -s tests` (expect 65 tests passing).

Then check at least these edge cases and add unit tests for them:
1. Timing-bucket boundaries: round_time_s exactly 20, 40 and 70,
   and just above each — pin down and document which bucket each
   boundary value falls into.
2. Empty input and input with no operator events (sample 0).
3. Style thresholds: early_share exactly 0.5 and exactly 0.25.
4. Per-player profiles: operator events without a player name are
   excluded (never invent identity); ordering when two players
   have equal sample sizes.
5. Tie behaviour for top_zones / primary_role when counts are equal.

Fix only genuine bugs your tests expose. Finish by re-running the
full suite and summarising: files changed, tests before -> after,
any bug found and fixed, and the exact test command output.
```

## Step-by-step (entrant personally; ~35–60 min)

### Before you start

1. **(~3 min) Confirm GitHub `main` is current.** Air clones the
   remote, not your disk. Open
   <https://github.com/nahidadahina/skyline-scout> and check that
   `JETBRAINS_AI.md`, `tests/test_replay_data.py` and the 65-test
   suite are on `main`. If GitHub `main` is behind, push/sync first
   and only then start — otherwise Air reviews stale code.
   中文：先确认 GitHub 上 main 是最新版，Air 只看远程仓库。
2. **(~1 min) Have both logins ready**: your JetBrains Account (the
   one with All Products Pack + AI Ultimate redeemed) and your
   GitHub account `nahidadahina`. Do not paste any password, token
   or redemption code into the Air task prompt or chat.
   中文：准备好 JetBrains 账号和 GitHub 账号登录；任何密码/兑换码
   不要贴进任务里。

### Connect Air to GitHub (one-time)

3. **(~2 min) Open <https://air.jetbrains.cloud>** and log in with
   your JetBrains Account. If asked to pick a workspace, choose
   your **personal workspace** (paid personal license), not
   "create an organization". If only organization creation is
   offered, or you see "Contact support for details", stop and
   screenshot (see caveats above).
   中文：登录后选个人工作区，不要新建组织；出现付费/联系支持
   提示就停下截图。
4. **(~1 min) Onboarding questions** (first time only): pick the
   role that fits, then under "What would you like to do?" choose
   **Build software**. This lands on the New Task page.
5. **(~2 min) Connect GitHub**: follow the onboarding prompt, or go
   to avatar (bottom of sidebar) → **Settings → VCS Providers →
   GitHub → Connect**, then **Authorize** and complete GitHub's
   authorization flow. For a personal account this both installs
   the JetBrains Air GitHub App on your account and authorizes it
   to act for you (read code, push task branch, open PRs). It does
   not give you — or Air — access to repositories you cannot
   already access.
6. **(~3 min) Restrict repository access — important.** On GitHub's
   install/configure screen choose **"Only select repositories"**
   and select **only `nahidadahina/skyline-scout`**. Do **not**
   choose "All repositories". Read the permission list on that
   screen before confirming; if it asks for anything beyond
   repository contents / pull requests / issues / checks (e.g.
   administration, secrets, organization-wide access), stop and
   screenshot instead of approving.
   中文：仓库权限只选 skyline-scout 一个，不要选全部仓库；
   权限列表看清再点确认，超出预期就停。
7. **(~1 min) Verify** back in Air: Settings → VCS Providers shows
   GitHub connected with your account. If `skyline-scout` does not
   appear in the repository selector later, use **Manage Access**
   there to add it (a just-created repo can take a few minutes to
   appear; ours is not new, so it should list immediately).

### Run the task

8. **(~2 min) New Task**: repository `nahidadahina/skyline-scout`,
   branch `main`, agent **Junie** (keeps the story JetBrains-native
   and comparable with the six CLI rounds), default model unless
   you prefer another. Permission mode: pick the **least
   permissive mode that still allows file edits + running the test
   command** (exact mode names for Junie in the cloud are not
   documented in the pages checked — choose by description, avoid
   any "full access / no approval" option if an ask-first option
   exists). No environment configuration, no connectors, no
   secrets — the default environment should suffice.
9. **(~1 min) Paste the prompt above verbatim** and send. Note the
   time and, if shown, your AI-credit balance before starting.
10. **(~10–25 min, mostly waiting) Follow the run** in the Air
    editor. Approve command/file requests if the permission mode
    asks (expected: reading files, editing the two scoped files,
    running `python3 -m unittest`). If the agent tries to touch
    files outside the scope, install packages, or change headline
    numbers/labels, reply in the task chat telling it to stop and
    stay in scope. Remember: **every agent turn auto-commits and
    pushes the task branch to your public repo** — that is normal
    Air behaviour, but it means half-finished work is publicly
    visible on that branch until you delete it.
    中文：盯着跑，超范围就发消息纠正；注意每轮都会自动推
    task 分支到公开仓库，这是 Air 的正常行为。
11. **(~3 min) When it finishes, capture evidence immediately**
    (environment suspends after 75 min idle, archives after 24 h;
    the branch/PR persist, the chat view may not):
    - screenshot of the finished task (chat summary + diff) —
      crop out your email/account details before sharing it;
    - task branch name and latest commit SHA (shown in Air /
      GitHub);
    - agent + model + permission mode used, date/time (Beijing);
    - tests before → after and the agent's bug summary;
    - AI credits spent, if Air displays it.

### Review, PR, and record

12. **(~5–10 min) Review the diff** in Air or on GitHub (task
    branch vs `main`). Check: only `analysis.py` +
    `tests/test_analysis.py` changed; no dependency or data files;
    bucket/label semantics unchanged unless a real bug is
    explained. Then click **Create PR** in Air (or open the PR on
    GitHub from the task branch). Title suggestion:
    `Air cloud task: Operator profiler edge-case review + tests`.
    Put the prompt and test counts in the PR description.
13. **(~5 min) Verify independently before merging**: pull the
    task branch locally (or ask Muse to), run
    `python3 -m unittest discover -s tests` yourself and confirm
    the new count passes. Merge only if green and the diff is
    clean. If anything is off, leave the PR open with a comment —
    an honest open PR is still Air evidence; a broken `main` is
    not worth it this close to the deadline.
    中文：合并前本地再跑一遍测试；不对劲就留 PR 不合并，
    不要弄坏 main。
14. **(~5 min) Record it in `JETBRAINS_AI.md`** (template below),
    and update the three stale "Air not used" lines: the evidence
    card row `| Not used | JetBrains Air (declared honestly) |`,
    the "JetBrains Air was not used" sentence in *JetBrains
    tooling (verified)*, and the closing lines of rounds 3–5 / 6.
    Then update the Devpost Bonus Prize story to mention Air
    (one sentence + PR link) and re-submit before the deadline.
    中文：把结果写进 JETBRAINS_AI.md 并改掉三处"未用 Air"，
    Devpost Bonus 文案加一句 + PR 链接。
15. **(optional, ~2 min) Tighten access afterwards**: you may
    leave the GitHub App installed with only `skyline-scout`
    selected (useful if you run a second task), or remove it via
    GitHub → Settings → Applications → Installed GitHub Apps →
    JetBrains Air (exact menu wording may differ). Either way,
    never widen it to all repositories for this project.

## Evidence template for JETBRAINS_AI.md

```markdown
## JetBrains Air cloud task — Operator profiler review (YYYY-MM-DD)

- **Surface:** JetBrains Air in the browser (air.jetbrains.cloud),
  personal workspace, AI Ultimate license; agent Junie (<model>),
  permission mode <mode>. GitHub connected via the JetBrains Air
  GitHub App, access restricted to this repository only.
- **Task given:** review `operator_profile` /
  `operator_profiles_by_player`, add edge-case tests (bucket
  boundaries 20/40/70s, empty/no-operator input, style thresholds,
  unnamed-player exclusion, tie behaviour), fix only real bugs,
  zero dependencies kept. Full prompt in the PR description.
- **Result:** task branch `<branch>`, PR #<n> (<link>), merged
  <date / or: left open because …>. Files changed: <list>.
  Tests 65 -> <n>, all passing, re-verified locally by the entrant
  (`python3 -m unittest discover -s tests`).
- **Bugs found/fixed:** <none / description>. Headline numbers
  unchanged. AI credits spent: <n / not displayed>.
```

## Risks, plainly

- **Code leaves your machine**: the selected repository is cloned
  into a JetBrains-managed cloud VM/container, and prompts/code go
  to the model provider through JetBrains AI. `skyline-scout` is
  already public, so exposure is minimal — but never add secrets,
  tokens, or the local raw GRID CSVs (`data/grid_local/`, not in
  the public repo) to the task.
- **Authorization scope**: installing the GitHub App + OAuth
  authorization lets Air act as you on the repositories you select
  (push branches, open PRs). Mitigated by "Only select
  repositories" → `skyline-scout` only, and revocable afterwards.
- **Auto-push**: every agent turn is committed and pushed to a
  public task branch without waiting for your approval. Review
  before merging; delete the branch if the result is junk.
- **Credits**: the task spends AI Ultimate credits; exact cost is
  not published in advance. One scoped task should be small
  against 35 credits/30 days, but check the balance afterwards
  and do not start automations (recurring runs spend credits
  every trigger) for this.
- **License eligibility uncertainty**: see caveats — if the UI
  refuses cloud tasks on your redeemed licenses, stop; do not
  pay, do not create a billed organization. The honest
  "attempted, blocked by X" note plus screenshot is the fallback,
  and the six Junie CLI rounds remain the core Bonus evidence.
- **Time**: if setup fights you for more than ~20 minutes
  (repo not appearing, authorization loops), park it and protect
  the deadline — Air is a Bonus improvement, not worth risking
  the submitted entry.

## Sources (official JetBrains Air docs, read 2026-12-27)

- Get access to Air / licensing (modified 2026-12-22):
  <https://www.jetbrains.com/help/air/air-teams-licensing.html>
- Quickstart with cloud tasks (2026-12-22):
  <https://www.jetbrains.com/help/air/quickstart-with-cloud-agents.html>
- Connect repositories (2026-12-15):
  <https://www.jetbrains.com/help/air/connect-repositories.html>
- Source control — GitHub App install vs authorize (2026-12-09):
  <https://www.jetbrains.com/help/air/source-control.html>
- Run a task — auto-commit/push, suspend/archive (2026-12-15):
  <https://www.jetbrains.com/help/air/run-tasks-in-cloud.html>
- Supported agents in the cloud (2026-12-17):
  <https://www.jetbrains.com/help/air/supported-agents.html>
- JetBrains AI plans & credits (AI Ultimate 35 credits/30 days,
  1 credit = USD 1): <https://www.jetbrains.com/store/ai/>

## Task 2 — substantive production feature (next Air run)

> **Final prompt confirmed 2026-12-27:** the prompt below is the final
> version — copy the whole `text` block and paste it into the Air task
> as-is, no edits needed. Verified against the current repo:
> `analysis.zone_tendencies` and `analysis.analyze` exist with the
> signatures the prompt assumes, `shrunk_share` /
> `rank_tendencies_shrunk` / `tendencies_shrunk` do not exist yet (the
> task adds them), and the suite is currently **230 tests** (the prompt
> asks the agent to record the count itself, so no number is stale).
> Repository `nahidadahina/skyline-scout`, branch `main`, agent Junie,
> GitHub access already restricted to this repo from task 1.

Why this one: the first Air PR only added tests. This task ships a
real, user-visible production improvement that the corpus analysis
motivated: raw tendency shares over-rank thin samples (a 3/3 habit
outranks a 119/136 habit). The fix is empirical-Bayes shrinkage of
each tendency's share toward a league prior, exposed in the coach
report — production code in `analysis.py`, wired through
`analyze()`, with tests. Additive only: no existing field, label,
bucket, or headline number changes.

Paste this prompt verbatim into the Air task (repository
`nahidadahina/skyline-scout`, branch `main`, agent Junie):

```text
Implement empirical-Bayes shrinkage ranking for zone tendencies in
this repository. This is a production feature, not a test-only task.

Context: analysis.zone_tendencies ranks habits by raw share
(hits/sample), so a 3/3 habit outranks a 119/136 habit. Coaches
need thin samples pulled toward a prior. The corpus work in
docs/CORPUS.md shows most habits are league-generic, so the prior
is the league share for the same ability/zone when available.

Scope: analysis.py and tests/test_analysis.py only. Zero
dependencies (standard library only). Do not change any existing
field name, value, label, bucket definition, ordering of
zone_tendencies output, or headline number. Additive changes only.

First report `python3 --version` and run the existing suite:
`python3 -m unittest discover -s tests`. Record the test count.

Implement in analysis.py:

1. `shrunk_share(hits, sample, prior_share, prior_strength=20.0)`
   returning the Beta posterior mean
   (hits + prior_strength * prior_share) / (sample + prior_strength).
   Validate inputs: sample >= 0, 0 <= hits <= sample,
   0 <= prior_share <= 1, prior_strength > 0; raise ValueError
   otherwise. sample=0 returns prior_share.

2. `rank_tendencies_shrunk(tendencies, league_shares=None,
   prior_strength=20.0)` where tendencies is the list of dicts
   zone_tendencies returns (keys ability, zone, hits, sample,
   share, ...) and league_shares optionally maps
   (ability, zone) -> league share in [0, 1]. Return a NEW list of
   shallow-copied dicts (never mutate the input) each extended with:
   - "prior_share": league share used, or the mean share across
     the given tendencies when no league entry exists (state this
     fallback in the docstring; if tendencies is empty return []);
   - "shrunk_share": round(shrunk_share(...), 3);
   - "raw_rank" and "shrunk_rank": 1-based ranks by raw share and
     by shrunk share, ties broken by larger sample, then ability
     name alphabetically (deterministic).
   Sort the returned list by shrunk_rank.

3. Wire it into `analyze()`: add a top-level
   "tendencies_shrunk" key = rank_tendencies_shrunk(tendencies)
   (no league shares available in that path; the fallback prior
   applies and methodology_note gains one sentence saying thin
   samples are shrunk toward the mean tendency share with prior
   strength 20 and that raw shares are unchanged). Do not alter
   any other key or value in the analyze() output.

Add unit tests in tests/test_analysis.py covering at least:
- shrunk_share exact values (e.g. hits=3, sample=3, prior=0.5,
  strength=20 -> 13/23), sample=0, large sample converges to raw
  share, invalid inputs raise ValueError;
- the motivating case: 3/3 ranks below 119/136 after shrinkage
  with prior 0.5/strength 20, while raw_rank keeps 3/3 first;
- league_shares override changes prior_share and shrunk_share;
- input tendencies are not mutated; empty input returns [];
- analyze() output contains tendencies_shrunk with the same
  abilities as tendencies and existing keys unchanged.

Finish by re-running the full suite and summarising: files
changed, tests before -> after, the exact test command output,
and one worked example (3/3 vs 119/136) with numbers.
```

After the run: review the diff (only `analysis.py` +
`tests/test_analysis.py`), create the PR with title
`Air cloud task 2: empirical-Bayes shrinkage ranking for tendencies`,
verify locally, merge only if green, then record branch/PR/tests
in `JETBRAINS_AI.md` and add one Bonus-story sentence in
`DEVPOST_SUBMISSION.md`. 中文：第二个 Air 任务是真功能（收缩
排序），不是只加测试；跑完审 diff、建 PR、本地验绿再合并，
结果写进 JETBRAINS_AI.md。
