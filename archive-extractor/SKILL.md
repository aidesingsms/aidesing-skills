---
name: archive-extractor
description: "Extract compressed archives (ZIP, RAR, 7z, TAR, GZ, BZ2, XZ). Use when: user needs to decompress or extract files from archives. Supports password-protected archives and multiple formats."
homepage: https://github.com/openclaw/openclaw
metadata: { "openclaw": { "emoji": "📦", "requires": { "bins": ["unzip", "tar", "7z"] } } }
---

# Archive Extractor Skill

Extract files from compressed archives in various formats.

## When to Use

✅ **USE this skill when:**

- "Extract this ZIP file"
- "Unzip the archive"
- "Decompress the RAR file"
- "Extract files from 7z archive"
- "Uncompress tar.gz"
- "Extract with password"

## When NOT to Use

❌ **DON'T use this skill when:**

- Creating archives → use `zip`, `tar`, `7z` commands directly
- Listing archive contents without extracting → use `unzip -l`, `7z l`, `tar -tf`
- Repairing damaged archives → use specialized tools
- Converting between archive formats → extract then re-archive

## Supported Formats

| Format | Extension | Tool Used |
|--------|-----------|-----------|
| ZIP | `.zip` | `unzip` |
| RAR | `.rar` | `7z` (p7zip-rar) |
| 7-Zip | `.7z` | `7z` |
| TAR | `.tar` | `tar` |
| Gzipped TAR | `.tar.gz`, `.tgz` | `tar` |
| Bzipped TAR | `.tar.bz2`, `.tbz2` | `tar` |
| XZ TAR | `.tar.xz`, `.txz` | `tar` |
| Gzip | `.gz` | `gunzip` |
| Bzip2 | `.bz2` | `bunzip2` |
| XZ | `.xz` | `unxz` |

## Commands

### Extract to Current Directory

```bash
# ZIP
unzip archive.zip

# RAR
7z x archive.rar

# 7z
7z x archive.7z

# TAR
tar -xf archive.tar

# tar.gz / tgz
tar -xzf archive.tar.gz
tar -xzf archive.tgz

# tar.bz2 / tbz2
tar -xjf archive.tar.bz2
tar -xjf archive.tbz2

# tar.xz / txz
tar -xJf archive.tar.xz
tar -xJf archive.txz
```

### Extract to Specific Directory

```bash
# ZIP
unzip archive.zip -d /path/to/destination

# RAR, 7z
7z x archive.rar -o/path/to/destination
7z x archive.7z -o/path/to/destination

# TAR variants
tar -xf archive.tar -C /path/to/destination
tar -xzf archive.tar.gz -C /path/to/destination
tar -xjf archive.tar.bz2 -C /path/to/destination
tar -xJf archive.tar.xz -C /path/to/destination
```

### Extract with Password

```bash
# ZIP (interactive, or use -P for non-interactive)
unzip -P password archive.zip

# RAR, 7z (interactive prompt)
7z x archive.rar -p
7z x archive.7z -p
```

### List Contents Without Extracting

```bash
# ZIP
unzip -l archive.zip

# RAR, 7z
7z l archive.rar
7z l archive.7z

# TAR
tar -tf archive.tar

# tar.gz
tar -tzf archive.tar.gz
```

### Extract Specific Files

```bash
# ZIP - extract only specific files
unzip archive.zip "file1.txt" "folder/*.csv"

# 7z - extract specific files
7z x archive.7z file1.txt folder/*.csv

# TAR - extract specific files
tar -xf archive.tar path/to/file1.txt
```

### Preserve Permissions (TAR)

```bash
# Extract with preserved permissions
tar -xpf archive.tar
tar -xzpf archive.tar.gz
```

### Verbose Extraction

```bash
# Show files as they are extracted
unzip -v archive.zip
tar -xvzf archive.tar.gz
7z x archive.7z -bb1
```

## Installation of Required Tools

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install unzip p7zip-full p7zip-rar
```

### macOS
```bash
brew install p7zip
```

### RHEL/CentOS/Fedora
```bash
sudo dnf install unzip p7zip p7zip-plugins
```

## Quick Reference

| Task | Command |
|------|---------|
| Extract ZIP here | `unzip file.zip` |
| Extract ZIP to folder | `unzip file.zip -d folder/` |
| Extract RAR here | `7z x file.rar` |
| Extract 7z here | `7z x file.7z` |
| Extract tar.gz here | `tar -xzf file.tar.gz` |
| Extract tar.bz2 here | `tar -xjf file.tar.bz2` |
| List ZIP contents | `unzip -l file.zip` |
| List 7z contents | `7z l file.7z` |

## Notes

- Always verify archive integrity before extracting: `7z t archive.7z`
- Be cautious with archives from untrusted sources
- Password-protected archives require the correct password
- Some RAR formats may require non-free `unrar` instead of `p7zip-rar`
