#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║                      OBFUSCATOR v1.0                         ║
║           File Protection & Restoration Utility              ║
║                                                              ║
║  Safeguard your files with password-based encryption.        ║
║  Protect content into .obf format and restore when needed.   ║
╚═══════════════════════════════════════════════════════════════╝

Features:
  - Password-based AES-256 encryption (Fernet)
  - SHA-256 integrity verification
  - Protect single files or entire directories
  - Restore protected .obf files back to originals
  - Color-coded CLI with progress feedback
"""

import os
import sys
import json
import base64
import hashlib
import getpass
import argparse
from pathlib import Path
from datetime import datetime

try:
    from cryptography.fernet import Fernet, InvalidToken
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
except ImportError:
    print("\n[!] Missing dependency: cryptography")
    print("    Install it with: pip install cryptography")
    sys.exit(1)

# ──────────────────────────────────────────────
# ANSI Color Codes
# ──────────────────────────────────────────────
class Colors:
    HEADER  = "\033[95m"
    BLUE    = "\033[94m"
    CYAN    = "\033[96m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RESET   = "\033[0m"

def colorize(text, color):
    return f"{color}{text}{Colors.RESET}"

# ──────────────────────────────────────────────
# Banner
# ──────────────────────────────────────────────
BANNER = f"""
{Colors.CYAN}{Colors.BOLD}
  ╔═══════════════════════════════════════════════╗
  ║          ◆  O B F U S C A T O R  ◆           ║
  ║       File Protection & Restoration           ║
  ╚═══════════════════════════════════════════════╝{Colors.RESET}
{Colors.DIM}  Safeguard your data. Restore with control.{Colors.RESET}
"""

# ──────────────────────────────────────────────
# Encryption Helpers
# ──────────────────────────────────────────────
SALT_SIZE = 16
OBF_EXTENSION = ".obf"
METADATA_MARKER = b"OBFUSCATOR_V1"

def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a Fernet key from password + salt using PBKDF2."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480_000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key

def compute_checksum(data: bytes) -> str:
    """Compute SHA-256 checksum of data."""
    return hashlib.sha256(data).hexdigest()

# ──────────────────────────────────────────────
# Protect (Encrypt) a File
# ──────────────────────────────────────────────
def protect_file(filepath: str, password: str, output_dir: str = None) -> str:
    """
    Encrypt a file and save it as a .obf file.
    Returns the path to the protected file.
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    if not filepath.is_file():
        raise ValueError(f"Not a file: {filepath}")
    if filepath.suffix == OBF_EXTENSION:
        raise ValueError(f"File is already protected: {filepath}")

    # Read original content
    raw_data = filepath.read_bytes()
    checksum = compute_checksum(raw_data)

    # Derive encryption key
    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    fernet = Fernet(key)

    # Build metadata
    metadata = {
        "original_name": filepath.name,
        "original_size": len(raw_data),
        "checksum": checksum,
        "protected_at": datetime.now().isoformat(),
    }
    metadata_bytes = json.dumps(metadata).encode()

    # Encrypt content
    encrypted_data = fernet.encrypt(raw_data)
    encrypted_meta = fernet.encrypt(metadata_bytes)

    # Build .obf file structure:
    #   MARKER | salt(16) | meta_len(4) | encrypted_meta | encrypted_data
    meta_len = len(encrypted_meta).to_bytes(4, "big")
    obf_content = METADATA_MARKER + salt + meta_len + encrypted_meta + encrypted_data

    # Determine output path
    if output_dir:
        out_path = Path(output_dir) / (filepath.stem + OBF_EXTENSION)
    else:
        out_path = filepath.with_suffix(OBF_EXTENSION)

    out_path.write_bytes(obf_content)
    return str(out_path)

# ──────────────────────────────────────────────
# Restore (Decrypt) a File
# ──────────────────────────────────────────────
def restore_file(obf_path: str, password: str, output_dir: str = None) -> str:
    """
    Decrypt a .obf file and restore the original.
    Returns the path to the restored file.
    """
    obf_path = Path(obf_path)
    if not obf_path.exists():
        raise FileNotFoundError(f"File not found: {obf_path}")
    if obf_path.suffix != OBF_EXTENSION:
        raise ValueError(f"Not a protected file (expected {OBF_EXTENSION}): {obf_path}")

    raw = obf_path.read_bytes()

    # Validate marker
    marker_len = len(METADATA_MARKER)
    if raw[:marker_len] != METADATA_MARKER:
        raise ValueError("Invalid .obf file — missing header marker.")

    # Parse structure
    offset = marker_len
    salt = raw[offset : offset + SALT_SIZE]
    offset += SALT_SIZE
    meta_len = int.from_bytes(raw[offset : offset + 4], "big")
    offset += 4
    encrypted_meta = raw[offset : offset + meta_len]
    offset += meta_len
    encrypted_data = raw[offset:]

    # Derive key and decrypt
    key = derive_key(password, salt)
    fernet = Fernet(key)

    try:
        metadata_bytes = fernet.decrypt(encrypted_meta)
        decrypted_data = fernet.decrypt(encrypted_data)
    except InvalidToken:
        raise ValueError("Incorrect password or corrupted file.")

    metadata = json.loads(metadata_bytes.decode())

    # Verify integrity
    checksum = compute_checksum(decrypted_data)
    if checksum != metadata["checksum"]:
        raise ValueError("Integrity check failed — data may be corrupted.")

    # Determine output path
    original_name = metadata["original_name"]
    if output_dir:
        out_path = Path(output_dir) / original_name
    else:
        out_path = obf_path.parent / original_name

    out_path.write_bytes(decrypted_data)
    return str(out_path)

# ──────────────────────────────────────────────
# Inspect a .obf File (metadata only)
# ──────────────────────────────────────────────
def inspect_file(obf_path: str, password: str) -> dict:
    """Decrypt and return only the metadata of a .obf file."""
    obf_path = Path(obf_path)
    raw = obf_path.read_bytes()

    marker_len = len(METADATA_MARKER)
    if raw[:marker_len] != METADATA_MARKER:
        raise ValueError("Invalid .obf file.")

    offset = marker_len
    salt = raw[offset : offset + SALT_SIZE]
    offset += SALT_SIZE
    meta_len = int.from_bytes(raw[offset : offset + 4], "big")
    offset += 4
    encrypted_meta = raw[offset : offset + meta_len]

    key = derive_key(password, salt)
    fernet = Fernet(key)

    try:
        metadata_bytes = fernet.decrypt(encrypted_meta)
    except InvalidToken:
        raise ValueError("Incorrect password or corrupted file.")

    return json.loads(metadata_bytes.decode())

# ──────────────────────────────────────────────
# CLI Helpers
# ──────────────────────────────────────────────
def print_status(icon, msg, color=Colors.RESET):
    print(f"  {color}{icon}{Colors.RESET} {msg}")

def get_password(confirm=False):
    """Prompt for password securely."""
    pwd = getpass.getpass(colorize("  🔑 Enter password: ", Colors.YELLOW))
    if not pwd:
        print_status("✗", "Password cannot be empty.", Colors.RED)
        sys.exit(1)
    if confirm:
        pwd2 = getpass.getpass(colorize("  🔑 Confirm password: ", Colors.YELLOW))
        if pwd != pwd2:
            print_status("✗", "Passwords do not match.", Colors.RED)
            sys.exit(1)
    return pwd

def format_size(size_bytes):
    """Human-readable file size."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"

# ──────────────────────────────────────────────
# Interactive Mode
# ──────────────────────────────────────────────
def interactive_mode():
    """Run the utility in interactive menu mode."""
    print(BANNER)

    while True:
        print(f"\n{Colors.BOLD}  Choose an action:{Colors.RESET}")
        print(f"  {Colors.CYAN}[1]{Colors.RESET} Protect a file")
        print(f"  {Colors.CYAN}[2]{Colors.RESET} Restore a file")
        print(f"  {Colors.CYAN}[3]{Colors.RESET} Inspect a protected file")
        print(f"  {Colors.CYAN}[4]{Colors.RESET} Protect all files in a directory")
        print(f"  {Colors.CYAN}[5]{Colors.RESET} Exit")

        choice = input(colorize("\n  ➤ Your choice: ", Colors.YELLOW)).strip()

        if choice == "1":
            filepath = input(colorize("  📄 File path: ", Colors.BLUE)).strip().strip('"')
            pwd = get_password(confirm=True)
            try:
                result = protect_file(filepath, pwd)
                print_status("✔", f"Protected → {colorize(result, Colors.GREEN)}", Colors.GREEN)
                obf_size = os.path.getsize(result)
                print_status("ℹ", f"Size: {format_size(obf_size)}", Colors.DIM)
            except Exception as e:
                print_status("✗", str(e), Colors.RED)

        elif choice == "2":
            filepath = input(colorize("  📄 Protected file path (.obf): ", Colors.BLUE)).strip().strip('"')
            pwd = get_password()
            try:
                result = restore_file(filepath, pwd)
                print_status("✔", f"Restored → {colorize(result, Colors.GREEN)}", Colors.GREEN)
            except Exception as e:
                print_status("✗", str(e), Colors.RED)

        elif choice == "3":
            filepath = input(colorize("  📄 Protected file path (.obf): ", Colors.BLUE)).strip().strip('"')
            pwd = get_password()
            try:
                meta = inspect_file(filepath, pwd)
                print(f"\n  {Colors.BOLD}📋 File Metadata:{Colors.RESET}")
                print(f"     Name         : {colorize(meta['original_name'], Colors.CYAN)}")
                print(f"     Original Size : {colorize(format_size(meta['original_size']), Colors.CYAN)}")
                print(f"     SHA-256       : {colorize(meta['checksum'][:16] + '...', Colors.DIM)}")
                print(f"     Protected At  : {colorize(meta['protected_at'], Colors.CYAN)}")
            except Exception as e:
                print_status("✗", str(e), Colors.RED)

        elif choice == "4":
            dirpath = input(colorize("  📁 Directory path: ", Colors.BLUE)).strip().strip('"')
            pwd = get_password(confirm=True)
            dirpath = Path(dirpath)
            if not dirpath.is_dir():
                print_status("✗", "Not a valid directory.", Colors.RED)
                continue
            files = [f for f in dirpath.iterdir() if f.is_file() and f.suffix != OBF_EXTENSION]
            if not files:
                print_status("ℹ", "No eligible files found.", Colors.YELLOW)
                continue
            success, fail = 0, 0
            for f in files:
                try:
                    protect_file(str(f), pwd)
                    print_status("✔", f"{f.name}", Colors.GREEN)
                    success += 1
                except Exception as e:
                    print_status("✗", f"{f.name}: {e}", Colors.RED)
                    fail += 1
            print(f"\n  {Colors.BOLD}Summary:{Colors.RESET} {colorize(str(success), Colors.GREEN)} protected, {colorize(str(fail), Colors.RED)} failed")

        elif choice == "5":
            print(colorize("\n  👋 Goodbye!\n", Colors.CYAN))
            break
        else:
            print_status("⚠", "Invalid choice.", Colors.YELLOW)

# ──────────────────────────────────────────────
# CLI Argument Parser
# ──────────────────────────────────────────────
def build_parser():
    parser = argparse.ArgumentParser(
        prog="obfuscator",
        description="Obfuscator — File Protection & Restoration Utility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python obfuscator.py protect secret.txt
  python obfuscator.py restore secret.obf
  python obfuscator.py inspect secret.obf
  python obfuscator.py                        (interactive mode)
        """,
    )
    sub = parser.add_subparsers(dest="command")

    # Protect
    p = sub.add_parser("protect", help="Protect (encrypt) a file")
    p.add_argument("file", help="Path to the file to protect")
    p.add_argument("-o", "--output", help="Output directory", default=None)

    # Restore
    r = sub.add_parser("restore", help="Restore (decrypt) a .obf file")
    r.add_argument("file", help="Path to the .obf file")
    r.add_argument("-o", "--output", help="Output directory", default=None)

    # Inspect
    i = sub.add_parser("inspect", help="View metadata of a .obf file")
    i.add_argument("file", help="Path to the .obf file")

    return parser

# ──────────────────────────────────────────────
# Main Entry Point
# ──────────────────────────────────────────────
def main():
    parser = build_parser()
    args = parser.parse_args()

    # No command → interactive mode
    if not args.command:
        interactive_mode()
        return

    if args.command == "protect":
        pwd = get_password(confirm=True)
        try:
            result = protect_file(args.file, pwd, args.output)
            print_status("✔", f"Protected → {colorize(result, Colors.GREEN)}", Colors.GREEN)
        except Exception as e:
            print_status("✗", str(e), Colors.RED)
            sys.exit(1)

    elif args.command == "restore":
        pwd = get_password()
        try:
            result = restore_file(args.file, pwd, args.output)
            print_status("✔", f"Restored → {colorize(result, Colors.GREEN)}", Colors.GREEN)
        except Exception as e:
            print_status("✗", str(e), Colors.RED)
            sys.exit(1)

    elif args.command == "inspect":
        pwd = get_password()
        try:
            meta = inspect_file(args.file, pwd)
            print(f"\n  {Colors.BOLD}📋 File Metadata:{Colors.RESET}")
            print(f"     Name         : {meta['original_name']}")
            print(f"     Original Size : {format_size(meta['original_size'])}")
            print(f"     SHA-256       : {meta['checksum']}")
            print(f"     Protected At  : {meta['protected_at']}")
        except Exception as e:
            print_status("✗", str(e), Colors.RED)
            sys.exit(1)


if __name__ == "__main__":
    main()
