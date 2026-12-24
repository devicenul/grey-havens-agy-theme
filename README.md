# The Grey Havens (Mithlond)

A paired **Light & Dark** Antigravity UI theme set at the western harbour of Mithlond — grounded warm sunset stone and sea-slate by day, moonlit silver sea and glowing harbour beacons by night, with a pale white Elven swan-ship sailing slowly into the western mist.

## What's Inside

- **Light Mode (`grey-havens-light`)** — Grounded warm sea-stone (`#eeeae4`), deep harbour-slate ink (`#1e232b`), twilight sea-blue primary (`#23527c`), burnished brass inline code (`#704914`), and coastal-teal links (`#175c73`).
  - Golden-rose western sunset over the Gulf of Lune with shimmering water reflections and slow coastal gulls.
- **Dark Mode (`grey-havens-dark`)** — Deep moonlit ocean-indigo (`#0c111b`), silver-mist text (`#e5ecf5`), warm harbour-lantern gold primary (`#ebb966`), starlight-cyan links (`#84c2eb`), and glowing harbour lighthouse beacons & quay lanterns.
- **The Departing Elven Ship (Both Modes):** A pale white swan-prowed Elven ship glides slowly from the harbour out across the calm sea, shrinking gently in perspective as it fades into the misty western horizon.

All color pairs pass WCAG 2.1 contrast checks automatically, all four SVGs stay under `400 KiB` (zero JS), and `@media (prefers-reduced-motion: reduce)` pauses every animation cleanly.

## How to Install

### Option 1: From a Release Zip (Easiest)

1. Download `grey-havens-theme.zip` from the [Releases](https://github.com/devicenul/grey-havens-agy-theme/releases) page.
2. Unzip it into your Antigravity plugins folder so you end up with `~/.gemini/config/plugins/grey-havens/`.

### Option 2: Straight from This Repo

```bash
git clone https://github.com/devicenul/grey-havens-agy-theme.git
mkdir -p ~/.gemini/config/plugins/grey-havens
cp -r grey-havens-agy-theme/{plugin.json,README.md,themes,assets} ~/.gemini/config/plugins/grey-havens/
```

## Applying & Reverting

- **Apply:** Open **Plugins** in Antigravity, enable **The Grey Havens**, and click **Apply** (or pick **The Grey Havens** under **Settings > Appearance > Preset**).
- **Revert:** Switch back to `Default` under **Settings > Appearance > Preset**, or remove `~/.gemini/config/plugins/grey-havens/`.

## Tweaking & Rebuilding

```bash
python3 -B tools/generate.py
```
