
<div align="center">
<p align="center">
  <img src="assets/logo.png" width="200" alt="Project Logo">
</p>

<h1 align="center">PixelCrypt</h1>

<p align="center">
  HIDE IN PLAIN SIGHT. PROTECT WHAT MATTERS.
</p>

**A Modular Multi-Media Steganography & File Protection Toolkit**

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-5.0.0-purple)](#)
[![Security](https://img.shields.io/badge/Security-AES--256--GCM-red)](#)

`IMAGE` · `AUDIO` · `VIDEO` · `TEXT` · `CRYPTOGRAPHY`

---

**Privacy isn't about hiding everything. It's about controlling what others can see.**

</div>


---

## 🧬 About PixelCrypt

**PixelCrypt** is a modular, Python-based steganography and file-protection toolkit designed to hide information inside ordinary media files.

It combines multiple steganographic techniques, cryptographic protection, compression, integrity verification, and automated analysis within one extensible framework.

Instead of simply encrypting information and leaving an encrypted file visible, PixelCrypt provides a way to embed protected payloads inside supported cover media.

Whether you're experimenting with image steganography, protecting sensitive files, analyzing suspicious media, or developing custom embedding algorithms, PixelCrypt brings these capabilities together through a unified command-line interface, interactive terminal mode, and graphical interface.

**The philosophy is simple:**

> Your data deserves protection. Your privacy deserves attention. Your creativity deserves freedom.

---

## 🚀 Core Features

### 1. Multi-Media Steganography

PixelCrypt includes a collection of embedding techniques across four media categories.

| Category  | Available methods                                  |
| --------- | -------------------------------------------------- |
| 🖼️ Image | LSB, LSB Scatter, LSB Matching, Bitplane, PVD, DCT |
| 🎵 Audio  | WAV-LSB, WAV-LSB2, Echo Hiding                     |
| 🎬 Video  | Video Frame LSB                                    |
| 📝 Text   | Zero-Width Characters, Whitespace                  |

Each method follows a common plugin interface, allowing the framework to discover and register supported techniques automatically.

### 2. Cryptographic Protection

PixelCrypt integrates authenticated encryption backends to protect embedded payloads.

| Algorithm         | Description                               |
| ----------------- | ----------------------------------------- |
| AES-GCM           | Authenticated encryption                  |
| ChaCha20-Poly1305 | Authenticated stream encryption           |
| Argon2id          | Memory-hard password-based key derivation |
| PBKDF2            | Password-based key derivation             |

Additional protection features:

- Optional password-based encryption.
- Optional keyfile integration.
- Configurable key derivation.
- Random salts and nonces.
- Encrypted metadata option.
- SHA-256 integrity fingerprinting.
- CRC32 header integrity checking.

Cryptographic operations are handled separately from the steganographic embedding layer.

### 3. Compression Engine

Supported compression algorithms:

- Zlib
- LZMA
- BZ2

Compression can reduce payload size before embedding, helping make better use of available cover capacity.

### 4. Security & Analysis Tools

PixelCrypt also includes utilities for examining and managing media:

- Steganalysis and suspicion scoring.
- Image histogram analysis.
- Chi-square analysis.
- Original-versus-stego comparison.
- Media information inspection.
- Embedding capacity estimation.
- Payload integrity verification.
- Batch encoding and decoding.
- File destruction utility.

Analysis results are indicators, not guarantees that a file is or is not carrying hidden information.

---

## 🖥️ Interfaces

PixelCrypt provides three ways to interact with its functionality.

### Command-Line Interface (CLI)

A command-driven interface for direct operations, scripting, and automation.

### Interactive Terminal

An interactive menu for users who prefer navigating operations without memorizing command arguments.

```bash
pixelcrypt interactive
```

### Graphical User Interface (GUI)

A PyQt6 desktop interface with dedicated sections for:

- Encoding
- Decoding
- Analysis
- Batch operations
- File information
- Settings
- Destruction utility

Launch it with:

```bash
pixelcrypt gui
```

*Hardware compatibility note: Standard PyQt6 binary wheels may require CPU instruction sets unavailable on older processors. A compatible Qt build may be necessary on legacy hardware.*

---

## ⚙️ Installation

### Requirements

- Python 3.10 or newer
- pip
- Git
- Supported operating system: Linux, Windows, or macOS, subject to dependency and hardware compatibility

### 1. Clone the repository

```bash
git clone https://github.com/script-ill/pixelcrypt.git
```

```bash
cd pixelcrypt
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```powershell
.venv\Scripts\activate
```

### 3. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 4. Install PixelCrypt

```bash
python -m pip install -e .
```

### 5. Verify installation

```bash
pixelcrypt --version
```

Check available methods:

```bash
pixelcrypt methods
```

Run the built-in self-test:

```bash
pixelcrypt selftest
```

---

## 💻 Usage

### Interactive mode

```bash
pixelcrypt interactive
```

### Launch GUI

```bash
pixelcrypt gui
```

### Display available commands

```bash
pixelcrypt --help
```

### Hide a text message inside an image

```bash
pixelcrypt encode \
  -i photo.png \
  -m "Hello from PixelCrypt" \
  -o secret.png \
  -p "YourStrongPassword"
```

### Hide a file inside an image

```bash
pixelcrypt encode \
  -i photo.png \
  -f confidential.zip \
  -o protected.png \
  -p "YourStrongPassword" \
  --compress
```

### Extract a hidden payload

```bash
pixelcrypt decode \
  -i protected.png \
  -p "YourStrongPassword" \
  --extract recovered.zip
```

### Verify payload integrity

```bash
pixelcrypt verify \
  -i protected.png \
  -p "YourStrongPassword"
```

### Use a different image algorithm

```bash
pixelcrypt encode \
  -i photo.png \
  -m "Hidden message" \
  -o output.png \
  --method pvd
```

### Hide data inside audio

```bash
pixelcrypt encode \
  -i cover.wav \
  -f confidential.zip \
  -o output.wav \
  --method wav-lsb2 \
  -p "YourStrongPassword"
```

### Analyze a suspicious file

```bash
pixelcrypt steganalyze -i suspect.png
```

### Compare original and modified images

```bash
pixelcrypt analyze \
  -o original.png \
  -s protected.png \
  --type image
```

### Estimate embedding capacity

```bash
pixelcrypt capacity -i photo.png
```

### Inspect media information

```bash
pixelcrypt info -i photo.png
```

### Batch encoding

```bash
pixelcrypt batch-enc \
  "covers/*.png" \
  -d confidential.zip \
  -o output/
```

### List registered methods

```bash
pixelcrypt methods
```

---

## 🏗️ Architecture

PixelCrypt follows a modular architecture designed to separate the main responsibilities of the application.

```text
                    PIXELCRYPT
                         |
          +--------------+--------------+
          |              |              |
         CLI            GUI          Interactive
          |              |              |
          +--------------+--------------+
                         |
                    CORE ENGINE
                         |
          +--------------+--------------+
          |              |              |
       Encoder         Decoder        Verifier
          |              |              |
          +--------------+--------------+
                         |
                  PROCESSING PIPELINE
                         |
       +-----------------+------------------+
       |                 |                  |
   Compression       Cryptography       Integrity
       |                 |                  |
       +-----------------+------------------+
                         |
                  METHOD REGISTRY
                         |
       +-----------------+------------------+
       |          |          |              |
     Image      Audio      Video           Text
       |          |          |              |
       +----------+----------+--------------+
                         |
                  COVER MEDIA OUTPUT
```

### Architectural principles

- Modular design.
- Separation of cryptography and steganography.
- Plugin-based method registration.
- Shared encoding and decoding engine.
- Reusable processing pipeline.
- Centralized configuration.
- Extensible interfaces.

---

## 🔌 Plugin Architecture

PixelCrypt uses a method registry to discover and register steganographic plugins.

Custom methods follow the `StegoMethod` interface.

A method implements:

```python
capacity_bits()
embed()
extract()
```

Plugins can be registered using:

```python
@register_method
```

The registry handles method discovery and provides a common interface for the rest of the application.

See the plugin development documentation in `docs/` for the available project documentation.

---

## 🐍 Python API

PixelCrypt can also be integrated into Python applications.

### Example

```python
from pixelcrypt import encode, decode
from pixelcrypt.config import Config

# Configure the embedding operation
config = Config(
    method="pvd",
    password="YourStrongPassword",
    compress=True
)

# Embed a payload
result = encode(
    "cover.png",
    b"Hello from PixelCrypt",
    "output.png",
    config
)

print("Output:", result.output_path)
print("SHA256:", result.sha256)

# Extract the payload
decoded = decode(
    "output.png",
    Config(password="YourStrongPassword")
)

print(decoded.payload.decode("utf-8"))
```

---

## 🔐 Security Philosophy

PixelCrypt is designed around multiple layers of data protection.

**Layer 1 — Payload preparation**

Optional compression before embedding.

**Layer 2 — Cryptographic protection**

Authenticated encryption using supported cryptographic backends.

**Layer 3 — Steganographic embedding**

Embedding the resulting payload into supported cover media.

**Layer 4 — Integrity verification**

Header validation, CRC32 checking, and SHA-256 fingerprints.

These layers serve different purposes and should not be confused with one another.

### Important security considerations

- Steganography is not encryption.
- Encryption does not guarantee that hidden data cannot be detected.
- A weak password can compromise otherwise strong cryptography.
- Modified or recompressed media may destroy embedded payloads.
- Steganalysis results are heuristic and cannot guarantee detection.
- File overwriting cannot guarantee secure erasure on SSDs, journaling filesystems, or copy-on-write storage.

PixelCrypt is an experimental security toolkit and should not be treated as a certified secure storage or anonymity solution.

---

## 🧪 Testing

Run the built-in method round-trip tests:

```bash
pixelcrypt selftest
```

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest -ra
```

Run code-quality checks:

```bash
ruff check pixelcrypt
```

Run coverage:

```bash
pytest --cov=pixelcrypt
```

---

## 📂 Project Structure

```text
pixelcrypt/
│
├── .github/
│   └── workflows/
│
├── assets/
│   ├── covers/
│   └── icons/
│
├── docs/
│
├── examples/
│
├── pixelcrypt/
│   ├── analysis/
│   ├── cli/
│   │   └── commands/
│   ├── compression/
│   ├── core/
│   ├── crypto/
│   ├── gui/
│   │   ├── tabs/
│   │   └── widgets/
│   ├── methods/
│   │   ├── audio/
│   │   ├── image/
│   │   ├── text/
│   │   └── video/
│   ├── models/
│   ├── operations/
│   └── utils/
│
├── tests/
│
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── Makefile
├── LICENSE
└── README.md
```

---

## 🛣️ Project Direction

PixelCrypt is being developed as an extensible steganography and file-protection platform.

The long-term direction is to improve:

- Cross-platform compatibility.
- Legacy CPU support.
- GUI stability.
- Plugin development experience.
- Steganographic analysis.
- Automated testing.
- Documentation.
- Performance and resource efficiency.
- Media format support.

The architecture is intended to make future methods and capabilities easier to integrate without rewriting the entire application.

---

## 🤝 Contributing

Contributions, suggestions, bug reports, and new ideas are welcome.

You can contribute by:

1. Reporting bugs.
2. Improving existing methods.
3. Developing new steganographic plugins.
4. Improving CPU and operating-system compatibility.
5. Improving documentation.
6. Writing automated tests.
7. Suggesting architectural improvements.

Please test changes before submitting a pull request.

---

## ⚖️ License

PixelCrypt is released under the **MIT License**.

See [LICENSE](LICENSE) for details.

---

## 👨‍💻 Author & Project

**Developer:** Imin
**GitHub:** [@script-ill](https://github.com/script-ill)
**Project:** PixelCrypt

Built with Python, curiosity, experimentation, and a passion for cybersecurity.

---


---

<div align="center">

## ⚡ PixelCrypt

**Engineered for Privacy. Built for Possibility.**

Developed by **Imin** · Independent Developer

[GitHub](https://github.com/script-ill) · [Repository](https://github.com/script-ill/pixelcrypt)

<sub>© 2026 Imin. All rights reserved.</sub>

**HIDE IN PLAIN SIGHT. 🔐**

</div>


