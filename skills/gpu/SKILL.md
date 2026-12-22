---
name: gpu
description: Hand a heavy job to the user's free cloud GPU (GPU Switchboard) instead of grinding it on their laptop. Use when the user types /gpu, asks to use their GPU, or when a task would be slow or impossible on a laptop without a graphics card - sorting or tagging thousands of rows of text into categories, or when a model "needs a GPU". Also use to check free GPU hours, job status, or to collect results.
---

# GPU Switchboard

The user has a free cloud GPU (2 x T4, ~30 hours a week) on their own account. Jobs run in the
cloud, so they can close the laptop while it works. The engine is a Python script:

    ENGINE = <this skill's base directory>/../../engine/gpu.py

Run it as `python "<ENGINE>" <command>`. Talk to the user in plain words: "your GPU", "free hours",
"the job". Don't name the cloud provider unless they ask.

## When to offer it

Offer it, don't force it. Good fits:
- **Sort into categories:** tag every row of a CSV (reviews, posts, tickets, survey answers) into a
  list of categories. Worth it from roughly 500 rows up; below that, do it on the laptop.
- A model the user wants that "needs a GPU" and fits a recipe.

Recipes available today: **sort**. Others (find similar, find themes, audio to text, run a bigger
AI, make images) are planned: say so plainly if asked, don't improvise one.

## Commands

| Command | What it does |
|---|---|
| `hours` | Free GPU hours used and left this week |
| `run sort --data FILE --labels FILE [--text-col COL] [--id-col COL] [--try N] [--out DIR] [--cpu]` | Hand over a job; returns at once |
| `status [JOB]` | Unfinished jobs and where they stand |
| `collect [JOB]` | Download finished results into the output folder |
| `jobs` | Every job so far |
| `clean JOB` | Delete a finished job's uploaded copy of the data |
| `login` | Connect the account (opens an Allow page once) |

## How to run a sort job

1. **Check the inputs.**
   - The data is a CSV. Find the text column (`--text-col`) and an id column if there is one (`--id-col`).
   - Categories go in a text file, one per line, as `Name: what it covers`. If the user gave only
     names, write a short "what it covers" for each and show them the list first.
     Good descriptions matter more than anything else for quality.
2. **Check hours:** run `hours`. If less than 1 h is left, say so before going on.
3. **Try a small slice first:** `run sort ... --try 20 --wait`. Show the user 5 rows with their
   categories from `<out>/<file>_sorted.csv`. Ask if it looks right; adjust categories if not.
   - `--wait` waits while it queues and runs. The queue for a free GPU can take a few minutes or
     several hours. If the wait passes ~10 minutes, stop waiting (the job carries on) and tell the user.
   - To check the pipeline without the GPU queue, add `--cpu` (fine for ~20 rows, too slow for more).
4. **Run the full job** without `--wait`. Tell the user:
   - it's handed over, roughly how long (about 2 min of GPU per 1,000 rows x 12 categories,
     plus the queue), and that they can close the laptop.
   - how to get it back: "ask me to collect my GPU job" (you run `status`, then `collect`).
5. **When collected,** report: the output folder, the top categories from `category_counts.csv`,
   and how many rows fit no category ("none"). Offer to suggest new categories for the "none" rows.
6. Offer `clean JOB` once the user has the results, so their data doesn't stay in the cloud.

## Outputs (in the job's output folder, next to the data unless `--out` is given)

- `<file>_sorted.csv`: the user's own file with `categories`, `top_category`, `top_score` added
- `category_counts.csv`: rows per category
- `all_scores.csv`: every row's score for every category (0 to 1)
- `run_log.json`: GPU, model, seconds taken

## If something goes wrong

| What you see | Do this |
|---|---|
| "Not connected yet" | Ask the user to run `python "<ENGINE>" login` in their own terminal and press Allow |
| Job stays queued for hours | Normal on busy days; it uses no hours while waiting. Check back later |
| Job status `error` | Run `collect JOB`; it saves `job_log.txt` in the output folder. Read the last 30 lines |
| Many rows in "none" | Categories are too narrow or descriptions too short. Rewrite them and re-run |

Never print, copy or move the sign-in file in the user's home folder.
