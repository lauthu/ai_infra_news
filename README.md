# AI Infra News

An English AI infrastructure reading journal for people and agents. Start with the [daily digests](digests/), follow a question into the [topic notes](topics/), and use the [source cards](sources/) to check the original evidence. You can open a checkout in Obsidian or search it with `rg`. The [first edition](digests/2026-12-11.first.md) covers pipeline scheduling, KV cache placement, and speculative decoding.

## Read on the web

The [public reading site](https://lauthu.github.io/ai_infra_news/) groups English articles by edition. A technical entry links its mechanism, equations, figures and measurements to the primary paper, blog or implementation. Benchmark rows give the metric, unit, baseline and test conditions. The [search page](https://lauthu.github.io/ai_infra_news/search/) searches those conditions and table cells as well as titles and topics.

For example, the [CoRE entry](https://lauthu.github.io/ai_infra_news/2026-12-11/#item-12f50028d9622156ddfda7d0) shows how a contiguous prefix determines cache reuse. The same intervention lowered mean time to first token on the Codex trace and raised it on SWE-agent. Both comparisons link to the authors’ table.

The [Pages workflow](.github/workflows/pages.yml) rebuilds the site after a daily publication or relevant change on main. To rebuild manually, use **Run workflow**.

The [Nov 12–Dec 11 retrospective](https://lauthu.github.io/ai_infra_news/2026-12-11-retrospective/) covers 46 sources: 31 papers, engineering articles and releases from the initial review, plus 15 articles from four WeChat accounts. Start with the four findings at the top or search for a system such as SIDECAR, MegaOps or HiSparse. Each retrospective record in the JSON index includes the original publication day in Shanghai (`published_date`) and a separate review edition (`edition`). Coverage and selection notes are also in the [archived Markdown](digests/2026-12-11.retrospective.md).

The [Info page](https://lauthu.github.io/ai_infra_news/info/) lists the daily arXiv RSS categories and the English and Chinese topic keywords used to rank candidates. It also records the historical arXiv queries and groups archived WeChat articles by account and original publication date. Changes to either source configuration file trigger a Pages rebuild.

## Search and retrieve as an agent

The [versioned JSON index](https://lauthu.github.io/ai_infra_news/index.json) is the same dataset rendered by Pages. Each entry has a source ID shared with the collector and a dated permalink relative to the site root. The pair of `id` and `edition` identifies the exact appearance. Separate editions can cover different revisions of the same paper. The ordered `outline` field contains a heading, a technical explanation and its source URL for each reviewed point. Both search interfaces index these explanations, the source ID and the original URL. Search for an arXiv number such as `2612.16993` to find archived revisions or include the version (`2612.16993v1`) to narrow the results. Read `sources` for the configured categories, keywords and accounts, or filter `items` by `source_type == "wechat"` and `source_id` to enumerate a specific account. On matching records, `account_name` preserves the publisher’s native name and `published_date` is the Shanghai publication date.

In a checkout, search the current English editions with SQLite FTS5 and retrieve the complete matching record. Both commands write JSON to stdout and run offline.

```sh
python3 scripts/query.py search "KV cache TTFT" --limit 3
python3 scripts/query.py get 12f50028d9622156ddfda7d0 --edition 2026-12-11
```

To query a deployed snapshot, download it once and pass it to the same CLI. An agent without a checkout can read the file directly with any JSON client.

```sh
curl -fsSL https://lauthu.github.io/ai_infra_news/index.json -o /tmp/ai-infra-news-index.json
python3 scripts/query.py --index /tmp/ai-infra-news-index.json search "OpenSWE PCIe"
```

`formulas` pairs expressions with context and source links. `metrics` holds source-reported values, units, baseline descriptions, workload conditions and citations. An optional numeric `baseline_value` uses the reported value’s unit. `result_tables` keeps excerpts in source row and column order. `figures` points to figures and tables in the original. An empty list means the archive has no structured evidence in that field. Use dated permalinks to share findings and the field’s `source_url` to verify them.

## When and where to read it

[Daily digest on GitHub Actions](https://github.com/lauthu/ai_infra_news/actions/workflows/daily.yml) runs at **14:00 Asia/Shanghai (06:00 UTC)** on GitHub-hosted Linux. GitHub may start a scheduled run later during busy periods. Each published edition produces a [GitHub issue](https://github.com/lauthu/ai_infra_news/issues) assigned to the repository owner with a mention, the day's reading, and a link to the committed edition. GitHub handles mobile and email delivery according to your [notification settings](https://github.com/settings/notifications). The Mac can be off.

To run it now or retry, open the workflow, choose **Run workflow** on **main**, or use `gh workflow run daily.yml --ref main`. Re-running an edition reuses the published archive and delivery issue. A healthy run with no relevant items leaves the archive quiet. To review the English editing on an already published shortlist, enable **Re-edit a published edition into a review artifact only**. The preview uses cached feed revisions and reads the linked articles again. If the feed has changed, set `preview_snapshot` to the original collection run ID and attempt (for example, `12345-1`) while that cache is available. For a fresh WeChat-only editorial preview, use `gh workflow run daily.yml --ref main -f preview_wechat=true`. The review artifact is retained for three days.

## How an edition is produced

1. **Collect.** Read the [RSS and Atom feeds](config/feeds.json) and the [shared reading inbox](inbox/shared.md). GitHub's Actions cache carries the SQLite candidate and feed state between runners. If the cache expires, the next run rebuilds from the current feeds. The four WeChat subscriptions use public WeChat2RSS and BestBlogs mirrors. Each feed is checked against the account name and the account identifier in its original article links. The rolling feeds can miss older issues. The shared inbox is optional.
2. **Select.** Look back three Shanghai calendar days. Match the [interest profile](config/interests.json), prioritize fresh research and manually shared links, and consider at most five items, with at most two from one source. Selection compares pinned arXiv version numbers and GitHub release tags against committed cards. A new announcement time or an edit to the same release description does not repeat the item. Other sources use their update times. A new revision links to its previous card.
3. **Edit.** The hosted editor reads available public source material and writes English notes. Inference runs on the runner CPU with [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) and [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b9000). The downloads are pinned and checksum-verified. For source-rich material, the digest and source card include an English takeaway and a technical outline of the mechanisms and evidence available. Each point links back to the relevant section, paper revision or release change. Each card identifies the material it used. For WeChat, the editor checks the article body and publisher name. When the original requires verification, it can use a publisher-attributed feed excerpt and labels its coverage. When a verified WeChat article explains distinct technical mechanisms in multiple paragraphs, the editor can produce two or three English outline points. A shorter passage or attributed feed excerpt can still support a single English takeaway. Quantitative comparisons are recorded separately with their baseline and workload after review. A WeChat candidate with only metadata after editing is deferred and remains eligible within the selection window. The run summary gives the deferred count. For other sources, the editor can fall back to a labeled excerpt or link with a coverage note. For versioned arXiv papers, the editor also looks for anchored display equations, source figures and simple numeric results tables in the matching HTML revision. A table with merged headers or ambiguous cell alignment needs editorial review. A missing HTML version leaves the regular digest entry available.
4. **Archive.** Store one Markdown card per source revision, update topic notes where appropriate, and link the cards in the dated digest. The hosted editor checks each item against the reading site's supported source URLs and English text rules. It lists deferred IDs in the run summary and leaves their revisions available for a retry within the selection window. Before deployment, the job checks each source card, revision and outline against the public index and runs the tests. An editor can add benchmark measurements after checking the metric, baseline and workload against a primary source. A complete feed outage fails the run; a partial outage is recorded with the edition.
5. **Deliver.** After publication, the bot creates or reuses the date's issue. A retry after a notification failure can deliver an already-published digest without regenerating it. The Actions run log shows which stage succeeded.

Archiving, issue delivery, and the native Pages deployment use GitHub Actions credentials scoped to their respective jobs. GitHub-hosted runner time and cache usage count toward the repository owner's Actions allowance. No paid model API key is required.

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

Omit `--public` for a local draft that can include links outside the supported publishers. Use `--preview` with an empty directory outside the checkout to keep drafts separate from the archive. The editor can run locally in source-excerpt mode or use a compatible loopback model endpoint through `NEWS_MODEL_URL`. Local commands write to the checkout; GitHub Actions performs scheduled publication. An explicit `--date YYYY-MM-DD` chooses the edition date. Historical selection can only use material available in the local database or upstream feeds.


To build the reading site and run the full test suite locally, install the pinned formula converter in a virtual environment. Pages embeds native MathML in the HTML. Each equation has expandable source notation, and the JSON keeps the original `expression`. An optional `latex` field typesets an older formula recorded in compact text or Unicode.

```sh
python3 -m venv .state/pages-venv
.state/pages-venv/bin/python -m pip install --only-binary=:all: --require-hashes -r scripts/requirements-pages.txt
.state/pages-venv/bin/python -m unittest discover -s tests
.state/pages-venv/bin/python scripts/build_pages.py --output .state/pages
```
