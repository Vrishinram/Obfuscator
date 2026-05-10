# 🔒 Obfuscator

**File Protection & Restoration Utility**

Safeguard your files with password-based AES-256 encryption. Convert any file into a protected `.obf` format and restore it when needed — with integrity verification built in.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 **AES-256 Encryption** | Industry-standard Fernet encryption with PBKDF2 key derivation |
| 🛡️ **Integrity Verification** | SHA-256 checksums ensure data hasn't been tampered with |
| 📁 **Batch Processing** | Protect all files in a directory at once |
| 🔍 **File Inspection** | View metadata of protected files without restoring |
| 🎨 **Rich CLI** | Color-coded output with interactive and command-line modes |

---

## 📦 Installation

```bash
pip install -r requirements.txt
```

## 🚀 Usage

### Interactive Mode
```bash
python obfuscator.py
```
Launches a menu-driven interface to protect, restore, or inspect files.

### Command-Line Mode

**Protect a file:**
```bash
python obfuscator.py protect secret.txt
python obfuscator.py protect secret.txt -o ./protected/
```

**Restore a file:**
```bash
python obfuscator.py restore secret.obf
python obfuscator.py restore secret.obf -o ./restored/
```

**Inspect metadata:**
```bash
python obfuscator.py inspect secret.obf
```

---

## 📂 .obf File Format

```
[MARKER 13B] [SALT 16B] [META_LEN 4B] [ENCRYPTED_META] [ENCRYPTED_DATA]
```

- **Marker**: `OBFUSCATOR_V1` identifier
- **Salt**: Random 16-byte salt for key derivation
- **Metadata**: Original filename, size, checksum, timestamp (encrypted)
- **Data**: The actual file content (encrypted)

---

## ⚠️ Important Notes

- **Remember your password!** There is no recovery mechanism if you forget it.
- The original file is **not deleted** after protection — delete it manually if desired.
- Protected files use the `.obf` extension.

---

## 📄 License

MIT License
