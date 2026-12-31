# Social Accounts — Official Accounts and Key Individuals

A single game typically has many accounts: game official, publisher official, developer official, producer personal, art director personal, employee, fan repost — spread across Weibo, Bilibili, Douyin, Xiaohongshu, X, YouTube. Their content is unsynchronized, and their credibility and authority differ. Mixing them produces errors like "a producer's casual remark became an official announcement".

## Five account classes and their grades

| Class | Identification | Grade | Nature |
|---|---|---|---|
| **Game official** | Game name + platform verification; linked from official site footer | **S** | Equivalent to an official notice |
| **Publisher / studio official** | Company-name verification; mutual links with official site or careers page | **S** (state affiliation) | Official, but may lag the game account |
| **Core individual's own account** | Producer / director / art director, real-name or professional verification | **A** | First-hand, but a **personal statement**, not the company line |
| **Employee / ex-employee** | Current or former staff, personal or unverified | **B** | First-hand, unauthorized, prone to edits/deletion |
| **Fan / news repost** | Unverified, mainly reposts, fan works, relays | **C** | Lead only |
| **Lookalike** | Similar name/avatar, unverified | Exclude | Never log; may note as a risk |

**Key distinction: official account ≠ key individual's account.** A producer saying "we plan to reveal it next year" is a personal statement; only an official account or website notice is the company line.

## Five disciplines

### 1. Personal accounts are not company statements

State the person's identity explicitly: "producer Liang Qiwei said on his personal Weibo". For **release dates, pricing, layoffs, cancellations, equity, and financials**, always confirm via an official channel or notice; never state it as fact from a personal post alone.

Conversely, personal accounts often carry details official accounts omit (development process, team size, cut content) — valuable, but still A-grade first-hand, not S.

### 2. Deleted posts and screenshots are leads only

Posts are deleted, edited, or throttled.
- Original post still live → usable as A-grade evidence, link to the original.
- Original deleted, screenshots only → **downgrade to C-grade lead**, label "deleted, screenshots only", never a body fact.
- "Officials once said" via someone's paraphrase → trace the relay chain; if you cannot reach the original post, do not use it.

### 3. Multiple accounts for one subject are different lines — name the account

A game often has a global English account, Chinese account, JP/KR account, Bilibili account, Douyin account, publisher account, studio account. One announcement may appear on only one of them.

Cite "per *Phantom Blade Zero*'s official Weibo" or "per Kuro Games' global X account" — **never** "official social media said". This is `platform-parity.md` at the account level: same subject, different accounts, different lines.

### 4. Verify account ownership; do not judge by name

At least one of three checks: ① platform verification badge (company/institution); ② external link in the official site footer or press release; ③ mutual identification in an official notice. Avatars, names, and bios are easy to fake, especially around a game's first reveal.

### 5. Social media is for discovery, not final wording

Its value is **speed** — reveals, dates, and sudden changes often break there. Finalize against **stable** channels: official site, storefront, press release. Flow: social lead → official channel or second source → log and finalize. Social-only information goes to "unverified leads".

## Grading by content form (within one account)

| Content form | Grade | Note |
|---|---|---|
| Formal notice on official account (long post, notice image, date poster) | `S` | Equivalent to official release |
| Casual interaction / comment reply on official account | `A` | Informal, may be withdrawn |
| Long post by core individual (e.g. producer open letter) | `A+` | High information density, still personal; upgrades to `S` if simultaneously posted on official channels |
| Official account reposting third-party content | Grade of original publisher | Reposting does not upgrade the original |
| Official reply in comments | `B` | Informal, easily deleted |
| Employee personal disclosure | `B` | First-hand, unauthorized |
| Fan-made timeline / screenshot collection | `C` | Second-hand |

## Data-layer usage

### Account as entity

```bash
entity add --json '{
  "entity_type":"account",
  "canonical_name":"@handle",
  "aliases":["CN name / platform name"],
  "description":"platform, verification status, operator, role",
  "official_website":"profile URL",
  "related_entities":["entity_xxx"],
  "verification_status":"verified"
}'
```

Use relationships, not just prose: `account --speaks_for--> game/studio/person`; `account --operated_by--> studio/agency` (outsourced operation is common).

### Source points to the specific account

```bash
source add --json '{
  "source_name":"Phantom Blade Zero official Weibo · date announcement",
  "source_url":"https://weibo.com/...",
  "source_type":"official","source_level":"S",
  "platform":"social","region":"cn","account_handle":"@handle"
}'
```

`account_handle` groups multiple sources from one account and prevents mistaking repeated reposts by one account for multiple sources.

### Independence

Multiple posts by one account = **one `independence_group`**, never cross-verification. Same for relays: if account A reposts B's content, it is still one source (B's).

## Report wording

Write the account identity into the citation:

> Per *Phantom Blade Zero*'s official Weibo (verified corporate account) date announcement...
> Producer Liang Qiwei said on his personal Weibo (personal statement, not an official announcement)...

When an individual posts before the official account, note it in "Platform & Region Differences" or the risk section — the unusual publication sequencing is itself intelligence.

## Prohibitions

- Presenting a core individual's personal statement as an "official announcement"
- Using screenshots of deleted posts as body facts
- Writing "official social media said" without naming account and platform
- Counting multiple posts by one account as multiple independent sources
- Judging official identity from name and avatar
- Ignoring differences between global and Chinese accounts
