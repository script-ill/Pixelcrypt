"""Global constants — magic numbers, sizes, limits."""
from enum import Enum

MAGIC: int = 0xC0DE0005
VERSION: int = 2                      # header format version
HEADER_FIXED_SIZE: int = 16           # MAGIC(4) VER(1) FLAGS(1) METALEN(2) CRC(4) PLEN(4)

SALT_SIZE: int = 32
NONCE_SIZE: int = 12
KEY_SIZE: int = 32
DEFAULT_KDF_ITERS: int = 600_000
CHUNK_SIZE: int = 8192

# Header flags
FLAG_ENCRYPTED: int = 0x01
FLAG_COMPRESSED: int = 0x02
FLAG_META_ENCRYPTED: int = 0x04


class StepPhase(Enum):
    PRE_PROCESSING  = "PRE-PROCESSING"
    CRYPTOGRAPHY    = "CRYPTOGRAPHY"
    COMPRESSION     = "COMPRESSION"
    EMBEDDING       = "EMBEDDING"
    POST_PROCESSING = "POST-PROCESSING"
    EXTRACTION      = "EXTRACTION"
    DECRYPTION      = "DECRYPTION"
    DECOMPRESSION   = "DECOMPRESSION"
    FILE_IO         = "FILE I/O"
    INTEGRITY       = "INTEGRITY"
    ANALYSIS        = "ANALYSIS"
    DESTRUCTION     = "DESTRUCTION"


class StepCategory(Enum):
    BIT_MANIPULATION   = "Bit Manipulation"
    FILE_OPERATION     = "File Operation"
    CRYPTOGRAPHIC      = "Cryptographic"
    SIGNAL_PROCESSING  = "Signal Processing"
    IMAGE_PROCESSING   = "Image Processing"
    AUDIO_PROCESSING   = "Audio Processing"
    VIDEO_PROCESSING   = "Video Processing"
    DATA_SERIALIZATION = "Data Serialization"
    STATISTICAL        = "Statistical"
    SECURE_DELETION    = "Secure Deletion"


class MediaType(Enum):
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    TEXT  = "text"