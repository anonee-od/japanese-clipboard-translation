# Japanese translation via Linux clipboard

This simple tool automatically translates any Japanese text copied into the system clipboard, and optionally displays the results as a notification.

Read about my whole workflow including OCR here: <https://otherdemons.com/japanese-clipboard-translation/>

## Usage

1. (For Wayland) Install wl-clipboard (provides `wl-paste`).
  * On Debian/Ubuntu: `sudo apt install wl-clipboard`
  * On Arch Linux: `sudo pacman -S wl-clipboard`

2. Obtain the EDICT/JMdict file in XML format for your language and convert to SQL:
```bash
python3 import_jmdict.py JMdict.xml JMdict.db
```

3. (For Wayland) Run the watcher:
```bash
wl-paste --watch python clipboard_watcher.py JMdict.db
```

4. Copy some Japanese text to clipboard and translations will appear in the watcher output.

Optional dependency `pip install "fugashi[unidic-lite])"` will improve the results (tokenization).
