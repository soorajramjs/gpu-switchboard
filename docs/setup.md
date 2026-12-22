# Setup guide

*Draft. Steps marked (planned) describe the finished version.*

## 1. Get a free GPU account (everyone, ~10 minutes)

GPU Switchboard runs your jobs on free GPU hours from a cloud GPU provider, on **your own** free account. Today that's about 30 GPU hours a week, two T4 GPUs per job, and jobs of up to about 12 hours. No card.

1. When you first connect (step 2 below), GPU Switchboard opens the provider's sign-up page. Sign up; Google sign-in is fine.
2. Verify your phone number in the account settings. Without it, jobs can't use the GPU or download models.
3. Check it worked: your account page shows your free GPU hours for the week.

One account per person. Never make extra accounts to get more hours.

## 2. Pick your way in

### Claude plugin (planned)

1. In Claude Code, install the GPU Switchboard plugin.
2. Say "connect my GPU account". A page opens; press **Allow**. You'll see "Authentication Successful".
3. Ask for a job: "sort the reviews in reviews.csv into the themes in themes.txt".

### Local page (planned)

1. Download and double-click `GPU Switchboard Setup.exe`.
2. Open **GPU Switchboard** from the desktop.
3. **Connect my account** → press **Allow** on the page that opens.

### Command line (planned)

Needs Python 3.10+.

```bash
pip install gpu-switchboard
gpu login          # opens the Allow page once
gpu hours          # check your free hours
```

If the Allow page opens in a browser where you aren't signed in, copy the link from the terminal into the browser where you are. It still works, because it reports back to your own laptop.

## Where your sign-in lives

After you press Allow, a small sign-in file is saved in your home folder on your laptop. It's outside the project folder and blocked by `.gitignore`, so it never ends up on GitHub. To disconnect, run `gpu logout`, or revoke access from your GPU account's settings.

## Things that trip people up

| Problem | Fix |
|---|---|
| Job sits in "queued" | Free GPUs are busy. It doesn't use your hours while it waits, and it starts on its own |
| "Model download failed" inside a job | Your phone number isn't verified yet, so the job has no internet |
| Job lands on an older, slower GPU | The engine always asks for a T4 on every job; if you see this, update GPU Switchboard |
| Out of free hours mid-job | Nothing is lost. The job picks up where it stopped when next week's hours arrive |
| The Allow page opened in the wrong browser | Copy the link from the terminal into the browser where you're signed in |
