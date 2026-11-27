# Share Context

Send a single `.cntx` file to continue a task in a fresh Claude or ChatGPT chat. It carries the visible conversation, a note on where to pick up, and copies of the files you chose to include. The receiving chat can recover the included files byte for byte, even from a different account.

## Try it

1. Download `share-context-skill.zip` and `packing-demo.cntx` from [the latest release](https://github.com/AlexanderBoger/share-context/releases/latest). The sample contains synthetic data.
2. Install the skill for your chat once.
   - **Claude** — Open **Customize → Skills**, select **+**, then **Create skill → Upload a skill**. Upload the ZIP. Skills require code execution. [Claude instructions](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
   - **ChatGPT** — In an eligible workspace, go to **Plugins → Skills → Add → Upload from your computer** and upload the ZIP. Access depends on your workspace settings. [ChatGPT instructions](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
   - **Codex** — Extract the `share-context` folder into `~/.agents/skills/` or your repository’s `.agents/skills/`. Invoke the skill as `$share-context`. [Codex instructions](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
3. Open a fresh chat, attach `packing-demo.cntx`, and ask, “Continue from this `.cntx`. Tell me which files you recovered and what comes next.”

Then ask, “Use a 33 kg limit and update the dispatch note. Keep the delivery time.” The expected plan uses 2 A, 1 B, and 2 C crates for 149 units at 33 kg and a cost of 275, with delivery Friday at 14:00.

A previous bundle with a raw `.cntx` suffix was tested in a fresh ChatGPT web chat. Direct upload of the suffix in Claude remains unverified. If an uploader rejects `.cntx`, rename the same file to `.cntx.json` and retry.

## Share your own context

In the original chat, ask “Export this task to a `.cntx` file. Include `notes.txt` and `estimates.xlsx`.” Review the resulting file before sending it. Your friend can attach it in a fresh chat and ask it to continue. The export can include the conversation and files the exporter can access. The recipient’s chat supplies the model, tools, and permissions.

The same workflow runs locally with Python 3.8 or later. In `transcript.json`, put the selected messages in order as a JSON array. Each message has a `role` (`user` or `assistant`) and `text`. Assistant messages can also include `phase` (`progress` or `final`). Repeat `--file` for each attachment.

```sh
script=skills/share-context/scripts/cntx_bundle.py
python3 "$script" pack transcript.json --output shared-context.cntx --title 'Packing demo' --resume 'Check the final quantities' --file notes.txt
python3 "$script" inspect shared-context.cntx
python3 "$script" restore shared-context.cntx restored
```

`restore` writes `transcript.json`, `resume.json`, and the `attachments/` directory to a new destination. To try those commands with the repository sample, use [`examples/packing-demo.cntx`](examples/packing-demo.cntx) in place of `shared-context.cntx`.

## What the file carries

Version 0.2 uses UTF-8 JSON under the `.cntx` extension. It stores the transcript alongside a manifest and Base64-encoded file bytes keyed by SHA-256. The restore utility checks each attachment’s length and SHA-256 before writing it. The utility limits both the bundle and total extracted attachments to 64 MiB each. The bundle is plaintext, and anyone with a copy can read the messages and extract the files. Model weights, private reasoning, account memory, and provider-side session state stay with the provider.

## Download counts

GitHub reports a `download_count` per uploaded release asset. The skill ZIP and demo bundle each have their own count. Query each release to track skill ZIP downloads over time. People can download a file more than once, and a download count cannot measure installs. [Release assets API](https://docs.github.com/en/rest/releases/assets)

```sh
gh api --paginate repos/AlexanderBoger/share-context/releases \
  --jq '.[] | .tag_name as $tag | .assets[] | [$tag, .name, .download_count] | @tsv'
```

Repository owners and collaborators with push access can also see 14 days of full-clone activity under **Insights → Traffic**. [GitHub traffic](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository)
