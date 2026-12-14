# Hackathon
Count the seeds and be a winner

**Challenge page:** https://ramialbel.github.io/Hackathon/

How many seeds are in the kiwi? Segment them with InSegt3D, count them, and hand in your team's number on the challenge page.

1. **Register your team** once. The page opens a GitHub issue with your team name filled in; press *Create*.
2. **Hand in your count.** Pick your team and type the number. It is encrypted in your browser before it reaches GitHub, so only the organiser can read it. You can hand in again; your last answer counts.

A bot (`.github/workflows/intake.yml`) stores each registration and answer in `data/`, replies on the issue and closes it.

## For the organiser

- **Reveal:** open `reveal.html` on the site, load the private key file, type the target count and press *Show the ranking*. The key and the target stay in your browser. Closest count wins; on a tie, the earlier answer ranks first.
- **Close submissions:** edit `data/state.json` on GitHub to `{"open": false}`. New answers are then refused and the page shows that submissions are closed.
- The private key is **not** in this repository and must never be committed. Without it, the stored answers cannot be read.
- Reset for a new round: empty `data/teams.json` and `data/answers.json` (`{"teams": []}`, `{"answers": []}`).
