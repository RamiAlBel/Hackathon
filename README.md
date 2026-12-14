# Hackathon
Count the seeds and be a winner

**Challenge page:** https://ramialbel.github.io/Hackathon/

Register your team, then hand in your seed count. No account needed. Only your team's last count is considered.

---

## For the organiser

The page sends team names and counts to two Google Forms. Counts are only visible in your Google account.

### Set up the two Google Forms (once, about 5 minutes)

**Form 1, "Kiwi teams"**
1. On forms.google.com make a blank form with one *Short answer* question: `Team name`.
2. Settings → Responses: do **not** collect email addresses, and turn **off** any "Restrict to users in …" option, so no one has to sign in.
3. Responses tab → *Link to Sheets* → new spreadsheet.
4. In that spreadsheet: File → Share → *Publish to web* → the responses sheet, *Comma-separated values (.csv)* → Publish. Copy the link into `teamsCsv` in `config.js`. This makes the team names public, nothing else.
5. Back in the form: ⋮ menu → *Get pre-filled link* → type `TEAM` → *Get link* → *Copy link*. Paste it into `teamsFormLink`.

**Form 2, "Kiwi answers"**
1. A blank form with two *Short answer* questions: `Team name` and `Number of seeds`.
2. Same settings as above: no email addresses, no sign-in.
3. Do **not** publish its responses.
4. ⋮ → *Get pre-filled link* → type `TEAM` and `123` → *Get link* → *Copy link*. Paste it into `answersFormLink`.

Commit and push `config.js`. The page says "not set up yet" until all three links are filled in.

### During the workshop
- New team names show up on the page 2–3 minutes after registering (Google refreshes the published sheet with a delay).
- To close submissions: Form 2 → Responses → turn off *Accepting responses*.

### Reveal
1. Form 2 → Responses → *Link to Sheets*, then in the sheet File → Download → *Comma-separated values (.csv)*.
2. Open `reveal.html` on the site, load the CSV, type the target and press *Show the ranking*. The file and the target stay in your browser.

Closest count wins; on a tie, the earlier count ranks first. Each team's last count is used.
