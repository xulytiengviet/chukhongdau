"""LONG-REV-1 portable Python SDK, Long Ngo, Apache-2.0.
Mapping from LONG-VN-FOLD (MIT), see site/reversible/LONGFOLD-LICENSE.txt.
"""
import hashlib
import unicodedata

GROUPS = ["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"]
MAP = {c: g[0] for g in GROUPS for c in g[1:]}

def _scalar(text):
    if not isinstance(text, str):
        raise TypeError("Expected str")
    text.encode("utf-8", "strict")
    return text

def fold(text):
    return "".join(MAP.get(c, c) for c in unicodedata.normalize("NFC", _scalar(text)))

def encode(text):
    source = unicodedata.normalize("NFC", _scalar(text))
    return {"format": "LONG-REV-1", "folded": fold(source),
            "patches": [[i, c] for i, c in enumerate(source) if c in MAP]}

def decode(packet):
    if not isinstance(packet, dict) or packet.get("format") != "LONG-REV-1" or not isinstance(packet.get("patches"), list):
        raise ValueError("Invalid format")
    chars = list(_scalar(packet.get("folded")))
    prev = -1
    for patch in packet["patches"]:
        if not isinstance(patch, list) or len(patch) != 2:
            raise ValueError("Invalid patch")
        i, c = patch
        if (type(i) is not int or i <= prev or i >= len(chars)
                or not isinstance(c, str) or c not in MAP or MAP[c] != chars[i]):
            raise ValueError("Invalid patch")
        chars[i] = c
        prev = i
    result = "".join(chars)
    if unicodedata.normalize("NFC", result) != result or fold(result) != packet["folded"]:
        raise ValueError("Invalid reconstructed NFC text")
    return result

def pack(text):
    p = encode(text)
    p["sha256"] = hashlib.sha256(decode(p).encode("utf-8")).hexdigest()
    return p

def unpack(packet):
    result = decode(packet)
    if hashlib.sha256(result.encode("utf-8")).hexdigest() != packet.get("sha256"):
        raise ValueError("Checksum mismatch")
    return result
