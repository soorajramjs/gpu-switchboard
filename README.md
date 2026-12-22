<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
    <img src="docs/assets/banner-light.svg" alt="GPU Switchboard: a graphics card for people who don't have one" width="100%">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-b8743f?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/status-early%20build-16130f?style=flat-square" alt="Status: early build">
  <img src="https://img.shields.io/badge/GPU%20spend-%E2%82%B90-d2531c?style=flat-square" alt="GPU spend: zero">
  <img src="https://img.shields.io/badge/card%20needed-no-d2531c?style=flat-square" alt="Card needed: no">
  <img src="https://img.shields.io/badge/works%20in-Claude%20%C2%B7%20browser%20%C2%B7%20terminal-e0a36b?style=flat-square" alt="Works in Claude, browser or terminal">
</p>

<p align="center">
  <b>A graphics card for people who don't have one.</b><br>
  Hand over the heavy job, close the laptop, collect the results. Free, no card, no setup you can't do in ten minutes.
</p>

<p align="center">
  <a href="#how-it-works">How it works</a> ·
  <a href="#what-you-get">What you get</a> ·
  <a href="#three-ways-in">Three ways in</a> ·
  <a href="docs/setup.md">Setup guide</a>
</p>

<br>

> **Status: early build.** The Claude plugin and the command line work today, with one job type: **sort into categories**. The other job types and the local page are still being built; their screenshots are design previews.

## What is this

Most of us build on ordinary laptops. Basic graphics, 16 GB of memory, no GPU.

That's fine until a job needs one. Sorting 40,000 reviews into themes. Making a set of notes searchable by meaning. Turning 14 podcast episodes into text. Running a bigger AI model over every row of a sheet. On a laptop processor that's hours, or it doesn't run at all. "This model needs a GPU" is where a lot of side projects stop.

GPU Switchboard borrows one for you. You say what you want done. It picks the right recipe, sends the job to free cloud GPU hours on your own account, keeps an eye on it while your laptop sleeps, and drops the results back in your folder.

You never pick a model, set up a notebook or press run on a website.

## Why it exists

I'm not a GPU person. I build small things, and I kept hitting the same wall: the free GPU hours are out there, but using them by hand meant about ten steps across two websites, every single time. Zip the data, upload it, import a notebook, set the GPU, run, watch the logs, run again when the hours ran out, download, sort the files.

So I'm handing those ten steps to a script, and writing down which settings work for which job so nobody has to work it out again.

It's open source because the useful part isn't my account. It's the recipes and the plumbing. Install it, connect your own free account, and you have your own GPU.

## Caveats

- **Bring your own free account.** Every person uses their own free GPU hours. It can't lend my account to you, and the providers' rules don't allow that anyway. One account each; never stack accounts to get more hours.
- **Batches, not live.** Jobs come back in minutes to hours, not instantly. It can't sit behind a chat window or an app. For live AI text, see [Inference Switchboard](https://github.com/soorajramjs/inference-api-switchboard).
- **Free hours are limited.** Roughly 30 GPU hours a week today. Plenty for side projects, not for training big models.
- **Personal, non-commercial use.** That's the deal the free hours come with. If a project starts making money, move it to a paid GPU.
- **Your data goes to the cloud for the job.** It's uploaded privately to your own account, but it does leave your laptop. Don't send anything you aren't allowed to.

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/how-it-works-dark.svg">
    <img src="docs/assets/how-it-works-light.svg" alt="You ask, the engine on your laptop hands the job to free cloud GPU hours, results come back" width="100%">
  </picture>
</p>

You hand over the job; the engine on your laptop does the rest:

1. **Picks a recipe** for what you asked: which open model, which GPU, how to split the data.
2. **Checks your free hours** before starting, and tells you what the job will cost in hours.
3. **Tries a small slice first** (20 rows, 2 images) so you can check it's right before using real hours.
4. **Hands it over and watches.** You can close the lid.
5. **Carries on next week** if the hours run out mid-job. Finished pieces are never redone.
6. **Collects and merges** the results into your folder, with the settings saved beside them so you can run more the same way.

There's no server and nothing to host. The engine runs on your laptop; the GPU work runs on your own free account.

## What you get

| | |
|---|---|
| **Jobs in plain words** | "Sort into categories", "find similar", "find themes", "audio to text", "run a bigger AI over every row", "make images". Never a model name |
| **Recipes that already work** | Each job type ships with a tested model, GPU and batch size, so you're not guessing |
| **Try small first** | Every job offers a tiny test run before spending real hours |
| **Hours meter** | Free hours used and left this week, and what each job will cost, before you start |
| **Never lose work** | Saves piece by piece. A stopped or out-of-hours job picks up where it was |
| **Same settings next time** | Model, prompt, seed and settings are stored beside every result |
| **Claude knows it's there** | Once installed, Claude suggests it when a job would take hours on your laptop |
| **No keys in the repo** | Your sign-in stays on your laptop, outside the project folder |
| **Zero spend by design** | Free hours only, no card anywhere. At worst you wait for next week's hours |

### What people use it for

| Job | Example | What you get back |
|---|---|---|
| Sort into categories | 40k app reviews into 30 complaint themes | Your sheet with a theme column, plus counts |
| Find similar / search | 10k notes made searchable by meaning | A small index file your app or Claude can search |
| Find themes | Group feedback nobody has labelled yet | Groups with a name and examples for each |
| Audio to text | A season of podcast episodes | One transcript per episode, with timestamps |
| Run a bigger AI | Summarise or pull fields out of every row | Your sheet with the new columns filled in |
| Make images | 50 game sprites in one style | A folder of images and a contact sheet |

## Three ways in

Same engine, same recipes. Pick the door that suits you.

### 1. Just ask Claude

<p align="center"><img src="docs/assets/screen-claude.png" alt="Design preview: asking Claude Code to sort 40k reviews, with a 20-row test and the finished result" width="100%"></p>

Install the plugin once. From then on you ask in plain words, and Claude handles the rest. Claude also brings it up on its own when something would take hours on your laptop. **Works today.**

```
/plugin marketplace add soorajramjs/gpu-switchboard
/plugin install gpu-switchboard@gpu-switchboard
```

### 2. The local page: buttons, no terminal

<p align="center"><img src="docs/assets/screen-local-page.png" alt="Design preview: the local page with job types, a file, categories, an hours estimate and your running and finished jobs" width="100%"></p>

*Coming later.* Double-click the icon and a page opens in your browser. It runs on your own laptop (the address says `localhost`), so nothing is hosted and nobody else can see it. Pick a job, drop a file, press **Hand it over**.

### 3. The command line

Works today, with Python 3.10+:

```bash
python engine/gpu.py login
python engine/gpu.py hours
python engine/gpu.py run sort --data reviews.csv --labels themes.txt --try 20 --wait
python engine/gpu.py run sort --data reviews.csv --labels themes.txt
python engine/gpu.py collect
```

More on each, and the option we decided against, in [docs/ways-in.md](docs/ways-in.md).

## Run your own

You need a free GPU account (phone number, no card) and ten minutes.

1. Install the Claude plugin, or clone the repo for the command line.
2. Connect your account once and press **Allow** on the page that opens.
3. Hand over your first job. Try the 20-row test first.

The [setup guide](docs/setup.md) walks through each way in, with screenshots.

## Files that matter

| File | What it holds |
|---|---|
| [`recipes/`](recipes/) | One small folder per job type: model, GPU, batch size, how to split the data. Add your own here |
| [`engine/gpu.py`](engine/gpu.py) | Pack, hand over, watch, collect, merge back into your file |
| [`skills/gpu/`](skills/gpu/SKILL.md) | The Claude skill: when to offer the GPU and how to run a job |
| [`.claude-plugin/`](.claude-plugin/) | Makes this repo installable as a Claude plugin |
| [`site/`](site/index.html) | The one-file project website (`vercel.json` points Vercel at it) |
| [`docs/ways-in.md`](docs/ways-in.md) | How each way in works, and why there's no hosted website |

*Planned: more recipes, carry-over when hours run out mid-job, and the local page.*

## Try this as well

**[Inference Switchboard](https://github.com/soorajramjs/inference-api-switchboard)**: free AI text for your apps. One endpoint in front of every free AI provider; when one is busy, the next one answers. GPU Switchboard is its sister project for heavy batch jobs.

## License

MIT. Use it, fork it, add recipes.
