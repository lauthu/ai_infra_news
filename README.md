# AI Infra News

An English AI infrastructure reading journal for people and agents. Start with the [daily digests](digests/), follow a question into the [topic notes](topics/), and use the [source cards](sources/) to check the original evidence. You can open a checkout in Obsidian or search it with `rg`. The [first edition](digests/2026-12-11.first.md) covers pipeline scheduling, KV cache placement, and speculative decoding.

## Install the AI Infra News skill

The [ai-infra-news skill](skills/ai-infra-news/SKILL.md) searches the published archive from a coding project. It needs Python 3.9+ with SQLite FTS5. There is no service to start or model API key to configure for retrieval.

Run this [Skills CLI](https://github.com/vercel-labs/skills) command in the project that will use the skill. It installs the same skill for [Codex](https://developers.openai.com/codex/skills/) and [Claude Code](https://code.claude.com/docs/en/skills). For a single client, keep only its name after `--agent`.

```sh
npx --yes skills@1.11.0 add lauthu/ai_infra_news --project --skill ai-infra-news --agent codex claude-code --no-telemetry -y
```

Alternatively, copy the entire [skill folder](skills/ai-infra-news/) into `.agents/skills/ai-infra-news/` for Codex or `.claude/skills/ai-infra-news/` for Claude Code. Keep the scripts beside `SKILL.md` in their original subdirectory. Start a new session in that project.

- In Codex, try `$ai-infra-news Investigate SGLang HiCache host hits with slow time to first token. Check the code and propose one controlled experiment.`
- In Claude Code, try `/ai-infra-news Investigate SGLang HiCache host hits with slow time to first token. Check the code and propose one controlled experiment.`

See the [SGLang trial](docs/skill-sglang-hicache.md) for the queries, paper evidence and experiment design. To test the client independently after a dual installation, run these commands from the project root.

```sh
NEWS=.agents/skills/ai-infra-news/scripts/news.py
python3 -B "$NEWS" sync
python3 -B "$NEWS" --offline search "SGLang KV cache offloading" --limit 3
python3 -B "$NEWS" --offline study "HiCache" --coverage paper
python3 -B "$NEWS" --offline get 134d9f87b16c04106b784b00
```

The client fetches the public [JSON index](https://lauthu.github.io/ai_infra_news/index.json) on first use. Queries run locally. After one hour the next read checks for changes using the ETag. A failed automatic refresh marks the previous snapshot `stale`. Explicit `sync` reports failure. Use `--offline` to prevent network access or `--index FILE` to pin a downloaded index. The default cache is `$XDG_CACHE_HOME/ai-infra-news` or `~/.cache/ai-infra-news`. Set `AI_INFRA_NEWS_CACHE` to a writable directory to override it. Index refreshes update data only.

## Read on the web

[Daily Update](https://lauthu.github.io/ai_infra_news/) lists the daily digests by publication date, newest first. Expand **Summary** for a quick read, select a headline for the preferred reading, or open a date to see that digest in full. Previous and next links follow published days. **All dates** returns to the same day in the list. The first edition and retrospectives appear under **Special issues**. Use **Scope** in [Search](https://lauthu.github.io/ai_infra_news/search/) to search one issue or [browse all versions](https://lauthu.github.io/ai_infra_news/search/?edition=all).

A technical entry links its mechanism, equations, figures and measurements to the primary paper, blog or implementation. Benchmark rows give the metric, unit, baseline and test conditions. The [search page](https://lauthu.github.io/ai_infra_news/search/) searches those conditions and table cells as well as titles and topics.

For example, the [CoRE entry](https://lauthu.github.io/ai_infra_news/2026-12-11/#item-12f50028d9622156ddfda7d0) shows how a contiguous prefix determines cache reuse. The same intervention lowered mean time to first token on the Codex trace and raised it on SWE-agent. Both comparisons link to the authors’ table.

The [Pages workflow](.github/workflows/pages.yml) rebuilds the site after a daily publication or relevant change on main. To rebuild manually, use **Run workflow**.

The [Nov 12–Dec 11 retrospective](https://lauthu.github.io/ai_infra_news/2026-12-11-retrospective/) covers 46 sources: 31 papers, engineering articles and releases from the initial review, plus 15 articles from four WeChat accounts. Start with the four findings at the top or search for a system such as SIDECAR, MegaOps or HiSparse. Each retrospective record in the JSON index includes the original publication day in Shanghai (`published_date`) and a separate review edition (`edition`). Coverage and selection notes are also in the [archived Markdown](digests/2026-12-11.retrospective.md).

The [Info page](https://lauthu.github.io/ai_infra_news/info/) lists the daily arXiv RSS categories and the English and Chinese topic keywords used to rank candidates. It also records the historical arXiv queries and groups archived WeChat articles by account and original publication date. Changes to either source configuration file trigger a Pages rebuild.

## Search and retrieve as an agent

The [versioned JSON index](https://lauthu.github.io/ai_infra_news/index.json) is the same dataset rendered by Pages. Each entry has a source ID shared with the collector and a dated permalink relative to the site root. The pair of `id` and `edition` identifies the exact appearance. Separate editions can cover different revisions of the same paper. The ordered `outline` field contains a heading, a technical explanation and its source URL for each reviewed point. Both search interfaces index these explanations, the source ID and the original URL. Search for an arXiv number such as `2612.16993` to find the current reading. Use **All versions** or `--history` to search earlier revisions. Include the version (`2612.16993v1`) to narrow the results. Read `sources` for the configured categories, keywords and accounts, or filter `items` by `source_type == "wechat"` and `source_id` to enumerate a specific account. On matching records, `account_name` preserves the publisher’s native name and `published_date` is the Shanghai publication date.

Pages and the CLI select **one reading per source ID before matching keywords**. An editorial review, a dated follow-up review, a retrospective or a conference study takes priority over an unreviewed draft. Among equally reviewed entries, the highest pinned arXiv revision wins, then the latest edition date. A regular digest breaks a same-day tie. A late correction to an older paper cannot displace a newer reviewed revision. If no review exists, the latest draft remains available with `reviewed: false`. Distinct source IDs stay separate, even when titles are similar.

For a JSON client, look up `current[id]` and find the matching `id` and `edition` in `items` or `study.papers`. When `reading` is `review`, take the summary and evidence from the nested `review` object, including `reviewed_on` and `changes`. Otherwise read the record itself. The CLI's default `get` returns that reading at the top level. Never fill gaps in a review with figures or measurements from the earlier draft.

Use `search --history` to include past editions, original text and change logs. The `current` flag identifies the preferred occurrence. Use `get ID --edition SLUG` for an exact archive record. Its top-level text retains the original and a supplementary `review` stays attached to its own edition. Dated links stay valid. On Pages, expand **Original edition** to compare the draft with its review.

In a checkout, search the English editions and conference study with SQLite FTS5 and retrieve the complete matching record. Both commands write JSON to stdout and run offline.

```sh
python3 scripts/query.py search "KV cache TTFT" --limit 3
python3 scripts/query.py get 12f50028d9622156ddfda7d0
python3 scripts/query.py search "2612.16993" --history
python3 scripts/query.py get 12f50028d9622156ddfda7d0 --edition 2026-12-11
```

To query a deployed snapshot, download it once and pass the local file to the CLI. For a standalone client, keep [query.py](scripts/query.py), [public_text.py](scripts/public_text.py) and [revisions.py](scripts/revisions.py) together. With `--index`, they use only the Python standard library and SQLite with FTS5. Search for a few matches first, then retrieve the evidence for the relevant IDs. A JSON client can also read the snapshot directly.

```sh
curl -fsSL https://lauthu.github.io/ai_infra_news/index.json -o /tmp/ai-infra-news-index.json
python3 scripts/query.py --index /tmp/ai-infra-news-index.json search "OpenSWE PCIe"
python3 scripts/query.py --index /tmp/ai-infra-news-index.json study --topic "KV Cache" --venue OSDI --coverage paper
```

`formulas` pairs expressions with context and source links. `metrics` holds source-reported values, units, baseline descriptions, workload conditions and citations. An optional numeric `baseline_value` uses the reported value’s unit. `result_tables` keeps excerpts in source row and column order. `figures` points to figures and tables in the original. An empty list means the archive has no structured evidence in that field. Use dated permalinks to share findings and the field’s `source_url` to verify them.

## Conference study

The [technical reading guides](https://lauthu.github.io/ai_infra_news/study/) follow 766 records from the [December 14 catalog](https://github.com/lauthu/ai_infra_news/blob/5bb51d4444e7b9ccbdad063ead46c3bc5772f6fa/config/proceedings.json). Start with the [topic comparisons](topics/conference-study.md), then open a paper to inspect the mechanism, evidence, limits and a proposed test. Each paper counts once under its primary topic. [Filter KV Cache papers at OSDI](https://lauthu.github.io/ai_infra_news/study/?topic=kv-cache&conference=OSDI) or combine any topic and conference with a year, evidence type and title keywords. Topic filters include related tags. Copy the URL to share a selection. All paper links and guides remain accessible with JavaScript disabled.

```sh
python3 scripts/query.py study --topic "KV Cache" --venue OSDI
python3 scripts/query.py study "prefetch" --topic "KV Cache" --coverage paper --limit 4
python3 scripts/query.py study "AllGather" --venue NSDI --year 2026
```

Use `study.papers` and `study.guides` in [index.json](https://lauthu.github.io/ai_infra_news/index.json). Match a comparison's `papers` to note IDs. Read `tags[0]` for the primary topic and check `coverage` before using a claim. The values `paper`, `slides` and `abstract` identify the source available to the reviewer. Only papers support cross-paper comparisons. For statistics, keep `result` together with `limits`, `version`, `evidence_url` and `result_page`. Page numbers start at one in the reviewed file, including cover sheets. Abstracts have no page locator. The venue record and the public manuscript may differ. The version label and SHA-256 identify the material used, including the text of an abstract when only that was available.

GPT-6.3 Astra Ultra reviewed the retrieved texts and separately checked the drafts against passages from the cited pages. Page anchors were checked against extracted text. The eight longest manuscripts received an additional check of their remaining pages. Text extraction can miss details embedded in plots. Results are author-reported. The review did not reproduce the experiments. The [study manifest](config/conference-study.json) pins membership separately from the changing weekly catalog. The English Markdown notes are the source for the review pages. Daily selection recognizes committed cards and moves on to new candidates.

## Conference papers

[Browse by venue and year](https://lauthu.github.io/ai_infra_news/info/#conferences) or [search titles](https://lauthu.github.io/ai_infra_news/search/?q=OSDI%20KV%20cache). The [catalog](config/proceedings.json) is a reading list. An entry identifies a paper, its venue and the topics matched by its title. Read the paper or an archived digest before relying on its conclusions.

```sh
python3 scripts/query.py papers "KV cache" --venue OSDI --year 2026
python3 scripts/query.py papers "collective communication" --limit 5
```

The same records are available under `sources.conferences.papers` in [index.json](https://lauthu.github.io/ai_infra_news/index.json). Daily conference entries live in `items` with `source_type` set to `conference`, plus `venue` and `venue_year`. Match the paper's `url` to `original_url` for a digest link. Where present, use the dated `review` before the original fields.

The [weekly workflow](.github/workflows/proceedings.yml) runs on Sundays at 08:27 Asia/Shanghai. It streams [DBLP's public XML](https://dblp.org/xml/) on a hosted runner and supplements recent editions from [USENIX](https://www.usenix.org/conferences), [MLSys](https://proceedings.mlsys.org/), [ICLR](https://iclr.cc/), [SC](https://supercomputing.org/) and [PVLDB](https://www.vldb.org/pvldb/). Only the screened title catalog is committed. A refresh never sends a digest issue.

- The [venue list](scripts/conferences.py) covers systems, networking, ML, architecture, databases and compilers. ISC means ISC High Performance. SC has a separate proceedings stream. [Selection rules](scripts/refresh_proceedings.py) use main proceedings identifiers, the PLDI issue of PACMPL, [SIGMOD issues of PACMMOD](https://2026.sigmod.org/sigmod_papers.shtml) and PVLDB volumes. Separate workshop and companion volumes are excluded. A selected volume can still contain posters, workshops, tutorials and artifact evaluations. For example, SIGCOMM 2026 includes [NAIC](https://conferences.sigcomm.org/sigcomm/2026/naic/), [HotOptics](https://conferences.sigcomm.org/sigcomm/2026/hotoptics/), [MOSAIC](https://conferences.sigcomm.org/sigcomm/2026/mosaic/) and [MemNetAI](https://conferences.sigcomm.org/sigcomm/2026/memnetai/). Volume years can differ from publication dates.
- The scan covers the current and previous calendar years, including papers already listed for the next edition. `first_seen` dates discovery by this archive. Coverage depends on indexing lag, publisher access and [title filters](config/conference-topics.json) that extend the [daily keywords](config/interests.json). A title match alone can miss relevant work or include a false positive.
- The daily selector uses up to one unfilled slot for a rotating proceedings paper. It checks URLs and normalized original titles against committed sources and the day's shortlist. A substantially renamed preprint may still need manual matching. The local editor reads the paper. The hosted fallback requires a title-matched publisher abstract and skips an unavailable source. A skipped paper remains in the catalog.

## When and where to read it

At **12:30 Asia/Shanghai**, the [local Codex editor](docs/local-editor.md) collects the public shortlist, drafts in English and checks claims against the original sources in a separate pass. It publishes a complete edition before 13:50 when the Mac and Codex are available. After today's work it checks every outstanding fallback article since December 14, 2026, even after several missed days. Each correction appears above the original on Pages and in the agent index. Reviews never resend old editions.

[Daily digest on GitHub Actions](https://github.com/lauthu/ai_infra_news/actions/workflows/daily.yml) runs at **14:00 Asia/Shanghai (06:00 UTC)** on GitHub-hosted Linux. GitHub may start a scheduled run later during busy periods. Actions reuses an edition already on main or runs the hosted fallback editor. Each published edition produces a [GitHub issue](https://github.com/lauthu/ai_infra_news/issues) assigned to the repository owner with a mention, the day's reading, and a link to the committed edition. GitHub handles mobile and email delivery according to your [notification settings](https://github.com/settings/notifications). The Mac can be off.

To run it now or retry, open the workflow, choose **Run workflow** on **main**, or use `gh workflow run daily.yml --ref main`. Re-running an edition reuses the published archive and delivery issue. A healthy run with no relevant items leaves the archive quiet. To review the English editing on an already published shortlist, enable **Re-edit a published edition into a review artifact only**. The preview uses cached feed revisions and reads the linked articles again. It excludes reviewed prose, figures and measurements. Changes to the article or an unavailable chart can affect the result. Check `result.json` in the download for a list of long-form drafts, then compare their source cards and evidence files against the originals. If the feed has changed, set `preview_snapshot` to the original collection run ID and attempt (for example, `12345-1`) while that cache is available. Set `preview_source` to a single source ID to review just that item. Previews run in a separate queue from scheduled publication. For a fresh WeChat-only editorial preview, use `gh workflow run daily.yml --ref main -f preview_wechat=true`. The review artifact is retained for three days.

## How an edition is produced

1. **Collect.** Read the [RSS and Atom feeds](config/feeds.json) and the [shared reading inbox](inbox/shared.md). GitHub's Actions cache carries the SQLite candidate and feed state between runners. If the cache expires, the next run rebuilds from the current feeds. The four WeChat subscriptions use public WeChat2RSS and BestBlogs mirrors. Each feed is checked against the account name and the account identifier in its original article links. The rolling feeds can miss older issues. The shared inbox is optional.
2. **Select.** Look back three Shanghai calendar days. Match the [interest profile](config/interests.json), prioritize fresh research and manually shared links, and consider at most five items, with at most two from one source. Selection compares pinned arXiv version numbers and GitHub release tags against committed cards. A new announcement time or an edit to the same release description does not repeat the item. Other sources use their update times. A new revision links to its previous card.
3. **Edit.** The local editor or hosted runner writes English notes from the original material. For a long article, the [technical editor](#technical-editor) writes a main finding, a practical explanation and up to six section-linked points. Release notes, short excerpts and WeChat translations use their own checks. WeChat requires a verified publisher and article or an attributed feed excerpt. If translation fails and only metadata remains, the article stays eligible for a retry within the selection window.
4. **Archive.** Store one Markdown card per source revision, update topic notes where appropriate, and link the cards in the dated digest. The hosted editor checks each item against the reading site's supported source URLs and English text rules. It lists deferred IDs in the run summary and leaves their revisions available for a retry within the selection window. Before deployment, the job checks each source card, revision and outline against the public index and runs the tests. An editor can add benchmark measurements after checking the metric, baseline and workload against a primary source. A complete feed outage fails the run; a partial outage is recorded with the edition.
5. **Deliver.** After publication, the bot creates or reuses the date's issue. A retry after a notification failure can deliver an already-published digest without regenerating it. The Actions run log shows which stage succeeded.

Local publication uses the project’s Git remote. Hosted publication, issue delivery and Pages deployment use separate GitHub Actions job permissions. The public repository uses a [standard GitHub-hosted Linux runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#standard-github-hosted-runners-for-public-repositories). No paid model API key is required.

## Technical editor

The local job uses GPT-6.3 Astra with ultra reasoning for writing and a separate technical review. See the [review procedure and JSON contract](docs/local-editor.md). The checks below describe the hosted fallback.

[Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) runs on the runner CPU through [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b9000). The [startup script](scripts/local_model.sh) verifies the pinned binary and [quantized weights](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q4_K_M.gguf), disables thinking and binds inference to loopback. If loading the model fails, the script tries Qwen2.5-1.5B-Instruct. The daily run reports the active model, long-form article IDs and evidence counts.

- **Source selection.** For versioned arXiv HTML, vLLM Blog and NVIDIA Developer Blog, the editor selects up to ten sections from the original, including the abstract or overview, implementation, setup, results and figure captions where available. Each point gets a separate model call with only its own section. The parser supplies citations. It never uses a model-generated URL.
- **Measurements.** The lead separates matched comparisons from peak results. The editor checks numeric expressions and units against the section and can retain a reported multiplier with its baseline and test conditions. On vLLM Blog it also reads same-origin static chart labels without executing scripts. Explicit baseline and optimized timings keep their batch, context and units together, including any distinction between a kernel, layer and full step. The archive stores these pairs in the evidence JSON for Pages and agent search.
- **Evidence limits.** These are source-reported results. Matching a value in the text cannot prove that a paraphrase preserves every condition or explains causality correctly. Check the cited passage before using a result for capacity planning. For papers, the editor also extracts anchored equations, figures and simple tables from the same revision. It skips ambiguous table layouts. Image-only figures and interactive charts without accessible text still need manual review.
- **Fallbacks.** A long-form note requires a summary, analysis and at least three supported points. When the article is too short, the model is unavailable or validation fails, the pipeline tries the short editor, attributed excerpts or a coverage note. Existing reviewed evidence takes precedence in the published archive.

## Make it yours

| Location | Use |
| --- | --- |
| [Shared inbox](inbox/shared.md) | Add a public article link from GitHub on desktop or mobile. A local ignored inbox file stays on the Mac and can be used in local runs. |
| [Sources](sources/) | Check one source revision, what it establishes, and the evidence limits. |
| [Technical evidence](evidence/) | Inspect the source-linked formulas, measurements, table excerpts and figure references used by Pages. |
| [Topics](topics/) | Read several sources together. Keep personal observations in the notes section. |
| [Digests](digests/) | Browse dated editions and follow links to the sources. |
| [Templates](templates/) | Use the [source](templates/source.md), [topic](templates/topic.md), or [digest](templates/digest.md) template for manual writing. |
| [Scripts](scripts/) | Inspect or reproduce collection, ranking, editing, and validation. |
| [Agent guide](AGENTS.md) | Find the conventions for reading and updating this archive. |

## Local use

Python 3.9+ can collect, select, and validate with the standard library. Run these commands from the repository root:

```sh
python3 scripts/collect.py
python3 scripts/brief.py
python3 scripts/edition.py --public
python3 scripts/check.py --public-archive
rg -ni 'prefix caching|KV cache|首 token' topics sources
```

Omit `--public` for a local draft that can include links outside the supported publishers. Use `--preview` with an empty directory outside the checkout to keep drafts separate from the archive. The editor can run locally in source-excerpt mode or use a compatible loopback model endpoint through `NEWS_MODEL_URL`. Set `NEWS_DEEP_MODEL=1` alongside that URL to enable section-by-section drafting on a compatible local model. These commands write only to the checkout. The scheduled editor works in its own temporary clone. An explicit `--date YYYY-MM-DD` chooses the edition date. Historical selection can only use material available in the local database or upstream feeds.


To build the reading site and run the full test suite locally, install the pinned formula converter in a virtual environment. Pages embeds native MathML in the HTML. Each equation has expandable source notation, and the JSON keeps the original `expression`. An optional `latex` field typesets an older formula recorded in compact text or Unicode.

```sh
python3 -m venv .state/pages-venv
.state/pages-venv/bin/python -m pip install --only-binary=:all: --require-hashes -r scripts/requirements-pages.txt
.state/pages-venv/bin/python -m unittest discover -s tests
.state/pages-venv/bin/python scripts/build_pages.py --output .state/pages
```
