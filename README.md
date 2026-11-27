# Share Context

**Send one file and let a friend pick up where you left off in ChatGPT or Claude.**

A `.cntx` file brings the conversation, the files you choose, and the next step into a fresh chat.

[Download the skill ZIP](https://github.com/AlexanderBoger/share-context/releases/latest/download/share-context-skill.zip) · [Download the demo .cntx](https://github.com/AlexanderBoger/share-context/releases/latest/download/packing-demo.cntx)

## 1. Install the skill once

Upload `share-context-skill.zip` as a ZIP. Pick the app you use.

- **Claude** — Go to **Customize → Skills → + → Create skill → Upload a skill**. Select the ZIP and switch on the new skill. If **Skills** is missing on a personal account, turn on **Create and edit files** under **Settings → Capabilities**. Claude supports skills on its free plan. [Claude help](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- **ChatGPT** — Go to **Plugins → Skills → Add → Upload from your computer**. Select the ZIP. The **Skills** tab is available in eligible workspaces. If you don't see it, you can use Claude. [ChatGPT help](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## 2. Try opening a .cntx file

Start a new chat, attach `packing-demo.cntx`, and send this message.

```text
Use Share Context to open this file. Which file did you recover, and when is the delivery?
```

The chat should report one recovered file, `packing-demo.cntx.json`, and a delivery time of **Friday at 14:00**. If the app rejects the `.cntx` upload, try renaming the demo to `demo-upload.cntx.json` and attaching it again.

## 3. Share your own chat

Open the chat you want to share. Attach any files you want to include if they aren't already there. Then send this message with your own filename, or leave out the last sentence if there are no files to include.

```text
Use Share Context to export this chat as a .cntx file with a short note on where to pick up. Include notes.txt.
```

Download the `.cntx` file the chat gives you. Review it before sending it because anyone with a copy can read its contents. Your friend can install the skill, open a new chat, attach your file, and ask **“Use Share Context to continue from this file.”**

<details>
<summary>Codex and command-line setup</summary>

**Codex** — Extract the `share-context` folder into `~/.agents/skills/` or your repository’s `.agents/skills/`. Invoke it as `$share-context`. [Codex instructions](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

**Command line** — Use Python 3.8 or later. Save the messages in `transcript.json` as a JSON array in conversation order. Each message has a `role` (`user` or `assistant`) and `text`. Assistant messages can also include `phase` (`progress` or `final`). Repeat `--file` for each attachment.

```sh
script=skills/share-context/scripts/cntx_bundle.py
python3 "$script" pack transcript.json --output shared-context.cntx --title 'Packing demo' --resume 'Check the final quantities' --file notes.txt
python3 "$script" inspect shared-context.cntx
python3 "$script" restore shared-context.cntx restored
```

`restore` writes `transcript.json`, `resume.json`, and an `attachments/` folder to a new destination. You can use [`examples/packing-demo.cntx`](examples/packing-demo.cntx) to try `inspect` and `restore`.

The `.cntx` 0.2 format uses UTF-8 JSON and Base64 file data. The restore utility checks each attachment’s length and SHA-256. It limits the bundle and the total extracted files to 64 MiB each. The receiving chat supplies its own model, tools, and permissions. The file includes the visible messages and selected files the exporter can access. Private reasoning and account memory stay with the provider.

</details>
