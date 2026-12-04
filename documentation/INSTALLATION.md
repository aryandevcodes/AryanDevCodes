# Installation

Target repository: `AryanDevCodes/AryanDevCodes`.

## 1. Copy the files
Unzip so that `pixel-studio/` sits next to your clone, then:

```bash
git clone https://github.com/AryanDevCodes/AryanDevCodes.git
cd AryanDevCodes
git checkout -b pixel-studio
cp README.md README.backup.md          # keep your old profile
cp -R ../pixel-studio/. .              # includes the hidden .github folder
git add .
git commit -m "feat: Pixel Studio profile"
git push -u origin pixel-studio
```

Open the branch on github.com and check the README there. Merge into `main` when happy.

## 2. Turn on the stats dashboard
1. **Settings > Actions > General > Workflow permissions**: choose *Read and write permissions*.
2. After merging to `main`: **Actions > Pixel stats > Run workflow**.
3. It then refreshes daily. Until the first run the card says "awaiting first sync".

If a run fails, the previous card stays in place. Branch protection on `main` would block the bot's push.
GitHub may pause scheduled workflows in a repository with no recent activity; re-enable it from the Actions tab.

## 3. Add your portrait
```bash
pip install Pillow
python3 tools/apply_portrait.py path/to/portrait.png
git add assets && git commit -m "feat: add pixel portrait" && git push
```
Use art already transformed to pixel style (8:9 ratio). A raw photo is only downsampled to 24 colours.
To go back to the placeholder, delete `assets/character/portrait.png` and run `python3 tools/build.py`.

## 4. Check on GitHub
- Light and dark theme, desktop and phone.
- Animations play (if you disabled autoplay for animated images in GitHub accessibility settings, they stay paused).
- With "reduce motion" on in your OS, the static SVG/PNG versions should load. This is untested on GitHub itself.
