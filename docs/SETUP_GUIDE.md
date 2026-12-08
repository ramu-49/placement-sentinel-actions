# Setup guide: from an empty GitHub account to the first alert

About 30 minutes. The commands work on a borrowed computer and leave no trace there: nothing is written to the computer's global Git settings and no password is saved. Replace `YOUR-USERNAME` with your GitHub username everywhere.

## Part 1: Get the four values (phone or browser)

1. **Gmail App Password**
   - Open <https://myaccount.google.com/security> and make sure **2-Step Verification** is on.
   - Open <https://myaccount.google.com/apppasswords>. In **App name**, type `Placement Sentinel` → **Create**.
   - Copy the 16-character password (e.g. `abcd efgh ijkl mnop`). It's shown only once.
2. **Telegram bot token**
   - In Telegram, open **@BotFather** → send `/newbot` → give it a name, then a username ending in `bot`.
   - Copy the token (looks like `123456789:AA...`).
3. **Telegram chat ID**
   - Open your new bot in Telegram and send it any message, e.g. `hi`.
   - In a browser, open `https://api.telegram.org/bot<TOKEN>/getUpdates`, with your token in place of `<TOKEN>`.
   - Find `"chat":{"id":123456789` and copy the number.
4. **Your Gmail address.**

## Part 2: Create the repository (github.com, signed in as you)

1. Click **+** (top right) → **New repository**.
2. Fill in the form:
   - **Owner:** your account
   - **Repository name:** `placement-sentinel-actions`
   - **Description:** `Telegram alerts for placement emails: Gmail checked every 10 minutes by GitHub Actions (IMAP headers, rule-based filter, no server).`
   - **Visibility:** **Public** (unlimited free Actions minutes; nothing private is ever written to the repo or its logs). If you choose **Private**, change the schedule to every 30 minutes later (Part 6, step 3).
   - **Do not** tick "Add a README", .gitignore or license. The repository must be empty.
3. Click **Create repository**. Keep the page open.

## Part 3: A temporary access token (so the borrowed computer can push)

1. Click your profile picture → **Settings** → **Developer settings** (bottom of the left menu) → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Fill in the form:
   - **Token name:** `push from borrowed laptop`
   - **Expiration:** 7 days
   - **Repository access:** **Only select repositories** → `placement-sentinel-actions`
   - **Permissions → Repository permissions:**
     - **Contents:** Read and write
     - **Workflows:** Read and write (needed to upload the `.github/workflows` files)
3. Click **Generate token** and copy it (`github_pat_...`). You'll paste it once in Part 4.

## Part 4: Upload the code from the terminal

1. **Download the zip.** Download `placement-sentinel-actions.zip` to the Downloads folder.
2. **Open a terminal.**
   - **Mac:** Spotlight → Terminal.
   - **Windows:** install Git for Windows if needed, then open **Git Bash**.
3. **Check Git is installed:**
   ```bash
   git --version
   ```
   You should see `git version 2.x`. On a Mac, if it asks to install the command-line tools, click **Install** and wait.
4. **Unpack into a temporary folder:**
   ```bash
   mkdir -p ~/tmp-sentinel && cd ~/tmp-sentinel
   unzip -q ~/Downloads/placement-sentinel-actions.zip
   cd placement-sentinel-actions
   ls -a
   ```
   You should see `.github`, `.gitignore`, `.env.example`, `README.md`, `classifier.py` and the other files. If the browser already unzipped it, use `cp -R ~/Downloads/placement-sentinel-actions ~/tmp-sentinel/` and then `cd ~/tmp-sentinel/placement-sentinel-actions` instead of the `unzip` line.
5. **Create the first commit, with your name set for this folder only:**
   ```bash
   git init
   git checkout -b main
   git config user.name "YOUR-USERNAME"
   git config user.email "YOUR-USERNAME@users.noreply.github.com"
   git add -A
   git commit -m "Initial commit: Placement Sentinel (GitHub Actions edition)"
   ```
   - `git config` without `--global` changes this folder only. The computer owner's settings stay as they are.
   - To have the commit linked to your profile picture, use the exact address from github.com → Settings → **Emails** ("…@users.noreply.github.com").
6. **Push, without saving the token on this computer:**
   ```bash
   git remote add origin https://github.com/YOUR-USERNAME/placement-sentinel-actions.git
   git -c credential.helper= push -u origin main
   ```
   - When asked for a **Username**, type your GitHub username.
   - When asked for a **Password**, paste the token. Nothing appears on screen while you paste; that's normal. Press Enter.
   - `-c credential.helper=` turns off every saved-password helper for this one command, so the token is not stored in the Keychain or Credential Manager.
   - **Expected:** `* [new branch] main -> main`.
7. **Refresh the repository page.** You should see the files and README, plus a yellow or green dot next to the commit: that's the **Tests** workflow running.

## Part 5: Settings (github.com, repository page)

1. **Workflow permissions:** **Settings** → **Actions** → **General** → scroll to **Workflow permissions** → choose **Read and write permissions** → **Save**.
2. **Secrets:** **Settings** → **Secrets and variables** → **Actions** → **New repository secret**. Add these four; each **Name** must be typed exactly:

   | Name | Secret |
   |---|---|
   | `EMAIL_ADDRESS` | your Gmail address |
   | `EMAIL_APP_PASSWORD` | the App Password |
   | `TELEGRAM_BOT_TOKEN` | the bot token |
   | `TELEGRAM_CHAT_ID` | the chat ID |

   Click **Add secret** after each one.
3. **(Optional) Alerts for mail already in the inbox:** on the same page, open the **Variables** tab → **New repository variable** → Name `ALERT_ON_FIRST_RUN`, Value `true` → **Add variable**. Skip this to start quietly.
4. **About box:** go back to the **Code** tab → gear icon next to **About** → paste the description → **Topics:** `github-actions`, `gmail`, `imap`, `telegram-bot`, `python`, `automation`, `placement` → **Save changes**.

## Part 6: First run and checks

1. **Run it:** **Actions** tab → **Check placement emails** (left list) → **Run workflow** → Branch `main` → green **Run workflow**.
2. **Watch the run:** after about 30 seconds, click the new run → **check-inbox**. Expected:
   - **Run inbox check:** `N messages in the last 3 days.` and `First run: recorded N messages without alerts.`
   - **Save seen_emails.txt:** `Update seen_emails.txt [skip ci]` and a push to `main`.
   - **Telegram:** "✅ Placement Sentinel is connected."
3. **Private repository only:** open `.github/workflows/check_inbox.yml` → pencil icon → change `"*/10 * * * *"` to `"*/30 * * * *"` → **Commit changes…** → **Commit changes**.
4. **Real alert test:**
   - From another email account, send your Gmail a message with the subject `Test: shortlisted for interview`.
   - Wait a minute, then **Run workflow** again.
   - **Expected:** a "📢 New placement update" alert, and the run log shows `1 alerts sent`.
   - Run it once more: **no** second alert, because the mail is now recorded.
5. **Tests:** **Actions** tab → **Tests** should show a green tick. To run them again: **Tests** → **Run workflow**.

From now on, the check runs by itself about every 10 minutes.

## Part 7: Clean up the borrowed computer

```bash
cd ~ && rm -rf ~/tmp-sentinel ~/Downloads/placement-sentinel-actions.zip
```

- **Delete the token:** github.com → Settings → Developer settings → Fine-grained tokens → **push from borrowed laptop** → **Delete**. It would also expire on its own after 7 days.
- **Sign out:** if you signed in to GitHub in the computer's browser, sign out (profile picture → **Sign out**).

## Part 8: If an older copy is still running

If an earlier repository (for example `Placement_Mails_Filter_VIT`) still checks the same inbox, you'll get every alert twice. In that repository, go to **Actions** → its check workflow → **⋯** (top right) → **Disable workflow**.

## Making changes later, without a computer

- **Filter rules:** open `classifier.py` on GitHub → pencil icon → edit → **Commit changes…**.
- **Schedule:** open `.github/workflows/check_inbox.yml` → pencil icon → change `cron` → **Commit changes…**.
- **Secrets:** Settings → Secrets and variables → Actions → click the secret → **Update**.
- **Pause alerts:** Actions → **Check placement emails** → **⋯** → **Disable workflow**. Enable it the same way.
