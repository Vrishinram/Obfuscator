<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:070B14,50:0F2922,100:00D4AA&height=210&section=header&text=Obfuscator&fontSize=52&fontColor=FFFFFF&fontAlignY=38&desc=AES-256%20(Fernet)%20File%20Encryption%20%26%20Integrity%20Utility&descAlignY=58&descSize=16" width="100%" alt="Obfuscator Banner"/>

<p>
  <strong>A lightweight Python CLI utility that protects files into an authenticated <code>.obf</code> container using PBKDF2-SHA256 (480,000 iterations), Fernet encryption, and SHA-256 integrity checks.</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Crypto-Fernet%20%2B%20PBKDF2-00D4AA?style=for-the-badge" alt="Cryptography"/>
  <img src="https://img.shields.io/badge/Integrity-SHA--256-10B981?style=for-the-badge" alt="SHA-256"/>
  <img src="https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge" alt="MIT License"/>
</p>

<p>
  <a href="#-overview">Overview</a> &bull;
  <a href="#-key-features">Features</a> &bull;
  <a href="#-architecture--format">Format</a> &bull;
  <a href="#-quick-start">Quick Start</a> &bull;
  <a href="#-project-structure">Structure</a>
</p>

</div>

---

## 🎯 Overview

**Obfuscator** is a self-contained single-file Python tool (`obfuscator.py`) for password-based file protection and restoration. Every protected file is packaged into a structured `.obf` binary with a random 16-byte salt, encrypted JSON metadata (filename, size, SHA-256 digest, timestamp), and encrypted file contents.

> [!IMPORTANT]
> **Remember your password.** There is no recovery mechanism if a password is lost. The original file is **not** automatically deleted after protection — remove it manually if needed.

---

## ✨ Key Features

| Feature | Description |
| :--- | :--- |
| **Strong Key Derivation** | `PBKDF2HMAC` with **SHA-256**, random 16-byte salt &amp; **480,000 iterations** |
| **Authenticated Encryption** | `cryptography.fernet.Fernet` encryption for both metadata and payload |
| **Integrity Verification** | SHA-256 checksum stored inside encrypted metadata and verified on restore |
| **Batch Directory Support** | Protect single files or entire directories in one pass |
| **Metadata Inspection** | Inspect `.obf` metadata without restoring the payload to disk |
| **Interactive &amp; CLI Modes** | Color-coded ANSI terminal UI plus `argparse` subcommands |

---

## 🏗️ Architecture &amp; `.obf` Binary Format

```mermaid
flowchart LR
    IN["Plaintext File"] --> HASH["SHA-256 Checksum"]
    PWD["User Password + 16B Random Salt"] --> KDF["PBKDF2-SHA256 (480k iters)"]
    KDF --> KEY["Fernet Key"]
    HASH --> META["Encrypted JSON Metadata"]
    KEY --> META
    IN --> ENC["Encrypted File Data"]
    KEY --> ENC
    META --> OUT["secret.obf Container"]
    ENC --> OUT
```

### Binary Layout

```text
[ MARKER (13B) ] [ SALT (16B) ] [ META_LEN (4B BE) ] [ ENCRYPTED_META ] [ ENCRYPTED_DATA ]
```

- **`MARKER`**: ASCII signature `OBFUSCATOR_V1`
- **`SALT`**: Cryptographically random 16-byte salt (`os.urandom(16)`)
- **`META_LEN`**: 4-byte big-endian length of the encrypted metadata blob
- **`ENCRYPTED_META`**: Fernet-encrypted JSON (`original_name`, `original_size`, `checksum`, `protected_at`)
- **`ENCRYPTED_DATA`**: Fernet-encrypted raw file bytes

---

## 🛠️ Tech Stack

- **Python 3** (`argparse`, `hashlib`, `json`, `getpass`, `pathlib`)
- **[`cryptography`](https://cryptography.io/)** (`>=41.0.0` — `Fernet`, `PBKDF2HMAC`, `SHA256`)

---

## 🚀 Quick Start

```bash
# 1. Clone & install
git clone https://github.com/Vrishinram/Obfuscator.git
cd Obfuscator
pip install -r requirements.txt

# 2. Interactive menu mode
python obfuscator.py

# 3. Protect a file
python obfuscator.py protect secret.txt
python obfuscator.py protect secret.txt -o ./protected/

# 4. Restore a file
python obfuscator.py restore secret.obf
python obfuscator.py restore secret.obf -o ./restored/

# 5. Inspect encrypted metadata
python obfuscator.py inspect secret.obf
```

---

## 📁 Project Structure

```text
Obfuscator/
├── obfuscator.py       # Complete CLI, interactive menu & .obf crypto engine
├── requirements.txt    # cryptography>=41.0.0
├── .gitignore
└── README.md
```

---

## 📄 License

Distributed under the **MIT License**.

---

<div align="center">

<p><strong>Built with 🔐 by Vrishin Ram K</strong></p>

<p>
  <a href="https://github.com/Vrishinram"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"/></a>
  <a href="https://linkedin.com/in/vrishin-ram-k"><img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"/></a>
  <a href="https://portfolio-vrishinrams-projects.vercel.app"><img src="https://img.shields.io/badge/Portfolio-00D4AA?style=for-the-badge&logo=googlechrome&logoColor=black" alt="Portfolio"/></a>
</p>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:070B14,50:0F2922,100:00D4AA&height=90&section=footer" width="100%" alt="Footer Wave"/>

</div>
