# AI Infra News

An English AI infrastructure reading journal for people and agents. Start with the [daily digests](digests/), follow a question into the [topic notes](topics/), and use the [source cards](sources/) to check the original evidence. You can open a checkout in Obsidian or search it with `rg`. The [first edition](digests/2026-12-11.first.md) covers pipeline scheduling, KV cache placement, and speculative decoding.

## Read on the web

The [public reading site](https://lauthu.github.io/ai_infra_news/) collects the English digests and links directly to their original publications. The full knowledge base, including the source cards, topic notes and revision history, is available in this public repository.

After the daily workflow publishes an edition, [Publish digest site](.github/workflows/pages.yml) renders just the English digest pages and deploys the static artifact to GitHub Pages. The site also updates after supported editorial changes on main. Use the Pages workflow’s **Run workflow** button to rebuild manually.

## When and where to read it

[Daily digest on GitHub Actions](https://github.com/lauthu/ai_infra_news/actions/workflows/daily.yml) runs at **14:00 Asia/Shanghai (06:00 UTC)** on GitHub-hosted Linux. GitHub may start a scheduled run later during busy periods. Each published edition produces a [GitHub issue](https://github.com/lauthu/ai_infra_news/issues) assigned to the repository owner with a mention, the day's reading, and a link to the committed edition. GitHub handles mobile and email delivery according to your [notification settings](https://github.com/settings/notifications). The Mac can be off.

To run it now or retry, open the workflow, choose **Run workflow** on **main**, or use `gh workflow run daily.yml --ref main`. Re-running an edition reuses the published archive and delivery issue. A healthy run with no relevant items leaves the archive quiet. To review the English editing on an already published shortlist, enable **Re-edit a published edition into a review artifact only**. The resulting Markdown is available as a workflow artifact for three days.

## How an edition is produced

1. **Collect.** Read the [RSS and Atom feeds](config/feeds.json) and the [shared reading inbox](inbox/shared.md). GitHub's Actions cache carries the SQLite candidate and feed state between runners. If the cache expires, the next run rebuilds from the current feeds. A feed may have stopped listing older items by then.
2. **Select.** Look back three Shanghai calendar days. Match the [interest profile](config/interests.json), prioritize fresh research and manually shared links, and consider at most five items, with at most two from one source. Committed source IDs and revision dates keep already covered versions out of later editions.
3. **Edit.** The hosted editor reads available public source material and writes English notes. Inference runs on the runner CPU with [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) and [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b9000). The downloads are pinned and checksum-verified. Each card identifies the material it used. When model inference or validation fails, the editor uses a labeled source excerpt or link with a coverage note. Performance results retain their attribution.
4. **Archive.** Store one Markdown card per source revision, update topic notes where appropriate, and link the cards in the dated digest. The job checks the archive and commits the generated Markdown to the public archive. A complete feed outage fails the run; a partial outage is recorded with the edition.
5. **Deliver.** After publication, the bot creates or reuses the date's issue. A retry after a notification failure can deliver an already-published digest without regenerating it. The Actions run log shows which stage succeeded.

Archiving, issue delivery, and the native Pages deployment use GitHub Actions credentials scoped to their respective jobs. GitHub-hosted runner time and cache usage count toward the repository owner's Actions allowance. No paid model API key is required.

## Make it yours

| Location | Use |
| --- | --- |
| [Shared inbox](inbox/shared.md) | Add a public article link from GitHub on desktop or mobile. A local ignored inbox file stays on the Mac and can be used in local runs. |
| [Sources](sources/) | Check one source revision, what it establishes, and the evidence limits. |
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
python3 scripts/edition.py
python3 scripts/check.py
python3 -m unittest discover -s tests
rg -ni 'prefix caching|KV cache|首 token' topics sources
```

The editor can run locally in source-excerpt mode or use a compatible loopback model endpoint through `NEWS_MODEL_URL`. Local commands write to the checkout; GitHub Actions performs scheduled publication. An explicit `--date YYYY-MM-DD` chooses the edition date. Historical selection can only use material available in the local database or upstream feeds.
