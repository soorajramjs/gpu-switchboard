# Three ways in (and one we decided against)

*Design draft, 22 Dec 2026. One engine underneath; these are just different doors to it.*

```
 Claude plugin ─┐
 Local page ────┼──►  engine (on your laptop)  ──►  free GPU hours (your account)
 Command line ──┘          recipes · hours · resume · collect
```

The rule that holds all of this together: **every door calls the same engine.** A recipe added once works in all three. The doors only differ in how you ask.

---

## 1. Claude plugin: "just ask"

**Who it's for:** anyone who already uses Claude Code (or Claude Desktop) and would rather describe the job than fill in a form.

**What's in it**

| Piece | What it does |
|---|---|
| `/gpu` skill | Turns "sort these reviews by theme" into a recipe, a test run, the real run and the merge |
| A short note for Claude | "This person has a borrowed GPU. When a job would take more than ~20 minutes on the laptop, or a model needs a GPU, offer it." This is what makes Claude bring it up on its own |
| Engine commands | The skill calls the same `gpu` commands as the terminal, so nothing is duplicated |

**The flow**

1. Install the plugin (one command in Claude Code).
2. Say "connect my GPU account". Claude opens the sign-in page; you press **Allow**.
3. Ask for a job. Claude:
   - picks the recipe and says what it'll cost in hours
   - runs a small test and shows you a sample
   - on your yes, hands it over and checks back on its own
   - when it's back, merges the results and tells you what's in them

**Converting what we have into this:** the skill is a `SKILL.md` with plain-language steps plus the engine commands. The "Claude knows you have a GPU" part is one line the installer offers to add to Claude's settings, only with the user's OK.

---

## 2. Local page: buttons, no terminal

**Who it's for:** people who've never opened a terminal. This is the beginner door.

**What "local" means:** a web page that runs on your own laptop. You open it in your normal browser, the address says `localhost`, and it's only visible to you. Nothing is hosted, nothing costs anything, and your sign-in never leaves the laptop.

**The flow**

1. Download `GPU Switchboard Setup.exe` (Mac: `.dmg`) and double-click it. It installs what it needs and puts an icon on the desktop.
2. Double-click the icon. The page opens.
3. **Connect my account.** If you don't have one, the page walks through it with pictures: sign up, verify your phone, press Allow. No card.
4. Pick a job in plain words, drop a file, fill one or two fields.
5. See the estimate ("about 1 h 10 min of GPU, leaves 25.2 h this week").
6. **Try 20 rows first**, check the sample, then **Hand it over**.
7. The job shows its progress. Close the laptop if you like. When it's done, it's marked **done** with **Open folder** and **Open in Excel**.

**Screens to build:** connect account · new job (as in the README preview) · your jobs · a results view with a sample and download buttons · settings (where results go, hours warning).

**Converting what we have into this:** a small page served by the engine itself on `localhost`, packaged with a one-click installer so the user never sees Python or Node.

---

## 3. Command line

**Who it's for:** people comfortable in a terminal, and scripts or scheduled jobs.

```bash
pip install gpu-switchboard
gpu login                                  # opens the Allow page once
gpu hours                                  # hours used and left this week
gpu run sort --data reviews.csv --labels themes.txt --out results/
gpu run sort ... --try 20                  # test slice only
gpu status                                 # your jobs
gpu collect 0003                           # fetch results if you were offline
gpu recipes                                # what jobs exist
gpu dash                                   # your usage page: hours left, where they went, every job
```

`gpu dash` writes `~/.gpu-switchboard/dashboard.html` on your own laptop and opens it. It reads your job records and asks the provider for your hours with the login already on your machine. The page holds no key and nothing is uploaded, so everyone who installs it sees only their own account.

This is also what the plugin and the local page call underneath.

---

## The option we decided against: a hosted website

The most beginner-friendly idea of all would be a normal website. Go to a URL, connect your account, upload, done. No install.

We're not building it, for now, because:

- **We'd hold other people's account access and data on our server.** That's a responsibility (security, privacy, uptime) this project doesn't want, and it's exactly what the local design avoids.
- **The providers' sign-in may not allow it.** The free GPU providers' sign-in flows are built for their own tools; a third-party website may not be allowed to use them at all.
- **It drifts toward "a service".** Free GPU hours are for personal use. A hosted site makes it easy to slide into running jobs for others, which breaks the providers' rules.
- **It needs hosting, which costs money,** against the "zero spend" rule.

If a provider ever offers a proper "sign in with" option for outside apps, this is worth revisiting. Until then: the local page gives beginners the same buttons without any of these problems.

---

## Build order

1. **Engine + two recipes** (sort, search), used through Claude by me for a few weeks.
2. **Claude plugin**, because it's the thinnest layer over the engine.
3. **Command line**, as it falls out of the engine for free.
4. **Local page + installer**, last, once the recipes are proven, since it's the most work and the most for beginners.
