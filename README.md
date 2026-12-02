<h1 align="center">ShareContext</h1>

<p align="center"><strong>Send an AI chat as a file. Pick up where it left off.</strong></p>

<p align="center">
  <a href="https://github.com/AlexanderBoger/share-context/releases/latest/download/share-context-skill.zip"><strong>Download the skill</strong></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/AlexanderBoger/share-context/releases/latest/download/packing-demo.cntx">Try the demo file</a>
</p>

A `.cntx` file carries the conversation, the files you choose, and a note on what to do next. Open it in a fresh ChatGPT or Claude chat.

```mermaid
flowchart LR
    accTitle: How ShareContext works
    accDescr: Export a chat to a .cntx file, then open the file in a new chat to continue.
    chat("Original chat") --> bundle[".cntx file"] --> resume("Fresh chat")
    classDef session fill:#F1F4FF,color:#18244B,stroke:#A1AED3
    classDef file fill:#2457FF,color:#FFFFFF,stroke:#2457FF
    class chat,resume session
    class bundle file
```

## Quick start

### 1. Install the skill

Upload `share-context-skill.zip` as a ZIP in the app you use.

- **Claude** — Go to **Customize → Skills → + → Create skill → Upload a skill**. Select the ZIP and switch on the new skill. If **Skills** is missing on a personal account, turn on **Create and edit files** under **Settings → Capabilities**. Claude supports skills on its free plan. [Claude help](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- **ChatGPT** — Go to **Plugins → Skills → Add → Upload from your computer**. Select the ZIP. The **Skills** tab is available in eligible workspaces. If you don't see it, you can use Claude. [ChatGPT help](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

### 2. Open the demo

Start a new chat, attach `packing-demo.cntx`, and ask:

```text
Use Share Context to open this file. Which file did you recover, and when is the delivery?
```

You should see one recovered file, `packing-demo.cntx.json`, and a delivery time of **Friday at 14:00**.

> [!TIP]
> If your app rejects the `.cntx` upload, rename the file to `packing-demo.cntx.json` and attach it again.

## Share your own chat

Open the chat you want to share. Attach any files you want to include if they aren't already there, then ask:

```text
Use Share Context to export this chat as a .cntx file. Include notes.txt and a short note on where to pick up.
```

Download the file and review it before sharing. Anyone with a copy can read its contents.

## Continue from a file

Install the skill, attach the `.cntx` file in a fresh chat, and ask:

```text
Use Share Context to continue from this file.
```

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
