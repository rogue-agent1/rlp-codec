#!/usr/bin/env python3
"""rlp_codec - Recursive Length Prefix encoding (Ethereum-style)."""
import sys

def encode(val):
    if isinstance(val, bytes):
        if len(val) == 1 and val[0] < 0x80: return val
        if len(val) < 56: return bytes([0x80 + len(val)]) + val
        l = _encode_length(len(val))
        return bytes([0xb7 + len(l)]) + l + val
    if isinstance(val, str): return encode(val.encode())
    if isinstance(val, int):
        if val == 0: return encode(b"")
        return encode(val.to_bytes((val.bit_length() + 7) // 8, "big"))
    if isinstance(val, list):
        payload = b"".join(encode(v) for v in val)
        if len(payload) < 56: return bytes([0xc0 + len(payload)]) + payload
        l = _encode_length(len(payload))
        return bytes([0xf7 + len(l)]) + l + payload
    raise TypeError(f"Cannot encode {type(val)}")

def _encode_length(n):
    return n.to_bytes((n.bit_length() + 7) // 8, "big")

def decode(data):
    val, _ = _decode(data, 0)
    return val

def _decode(data, i):
    b = data[i]
    if b < 0x80: return bytes([b]), i + 1
    if b <= 0xb7:
        n = b - 0x80
        return data[i+1:i+1+n], i+1+n
    if b <= 0xbf:
        ll = b - 0xb7
        n = int.from_bytes(data[i+1:i+1+ll], "big")
        return data[i+1+ll:i+1+ll+n], i+1+ll+n
    if b <= 0xf7:
        n = b - 0xc0
        return _decode_list(data, i+1, i+1+n), i+1+n
    ll = b - 0xf7
    n = int.from_bytes(data[i+1:i+1+ll], "big")
    return _decode_list(data, i+1+ll, i+1+ll+n), i+1+ll+n

def _decode_list(data, start, end):
    items = []
    i = start
    while i < end:
        val, i = _decode(data, i)
        items.append(val)
    return items

def test():
    assert encode(b"") == b"\x80"
    assert encode(b"dog") == b"\x83dog"
    assert encode([]) == b"\xc0"
    assert decode(encode(b"cat")) == b"cat"
    assert decode(encode([])) == []
    lst = [b"cat", b"dog"]
    assert decode(encode(lst)) == lst
    nested = [b"a", [b"b", b"c"]]
    assert decode(encode(nested)) == nested
    assert encode(0) == b"\x80"
    assert encode(1024) == b"\x82\x04\x00"
    print("rlp_codec: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: rlp_codec.py --test")
