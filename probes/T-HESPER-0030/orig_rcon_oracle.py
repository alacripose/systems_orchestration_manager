#!/usr/bin/env python3
"""Twin oracle: run the real ala_civ_bots_prototype scripts/rcon.py protocol on fixed inputs."""
import importlib.util
import pathlib
import sys

TARGET = pathlib.Path("/mnt/c/Users/ala/Documents/ala_civ_bots_prototype/scripts/rcon.py")
spec = importlib.util.spec_from_file_location("target_rcon", str(TARGET))
rcon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rcon)


class Sock:
    def __init__(self, data=b""):
        self.data = data
        self.pos = 0
        self.sent = b""

    def sendall(self, payload):
        self.sent += payload

    def recv(self, count):
        if self.pos >= len(self.data):
            return b""
        chunk = self.data[self.pos:self.pos + count]
        self.pos += len(chunk)
        return chunk


def row_send(label, rid, kind, body):
    sock = Sock()
    try:
        rcon.send_packet(sock, rid, kind, body)
        return "row %s ok len %d hex %s" % (label, len(sock.sent), sock.sent.hex())
    except Exception as exc:
        return "row %s refused %s reason %s" % (label, type(exc).__name__, exc)


def row_read(label, data):
    sock = Sock(data)
    try:
        rid, kind, body = rcon.read_packet(sock)
        encoded = body.encode("utf-8")
        return "row %s ok rid %d kind %d bodylen %d bodyhex %s" % (label, rid, kind, len(encoded), encoded.hex())
    except Exception as exc:
        return "row %s refused %s reason %s" % (label, type(exc).__name__, exc)


def read_packet_bytes(rid, kind, body_bytes, trailing=b"\x00\x00"):
    data = sid(rid) + sid(kind) + body_bytes + trailing
    return si(len(data)) + data


def sid(value):
    import struct
    return struct.pack("<i", value)


def si(value):
    import struct
    return struct.pack("<i", value)


rows = []
real = [
    ("real-world-save-storm", 11, 2, "ensouled save"),
    ("real-ensouled-list", 2, 2, "ensouled list"),
    ("real-ensouled-inspect-ash", 2, 2, "ensouled inspect Ash"),
    ("real-ensouled-memory-ash", 2, 2, "ensouled memory Ash"),
    ("real-ensouled-evidence-ash", 2, 2, "ensouled evidence Ash"),
    ("real-ensouled-spawnplayer-ash", 2, 2, "ensouled spawnplayer Ash"),
    ("real-ensouled-spawn-ash", 2, 2, "ensouled spawn Ash"),
    ("real-ensouled-humanprobe", 2, 2, "ensouled humanprobe"),
    ("real-ensouled-harness-status", 2, 2, "ensouled harness status"),
    ("real-ensouled-harness-cancel", 2, 2, "ensouled harness cancel"),
]
for label, rid, kind, body in real:
    rows.append(row_send(label, rid, kind, body))
rows.append(row_send("edge-empty-body", 0, 0, ""))
rows.append(row_send("edge-unicode-body", 7, 2, "café ☕"))
rows.append(row_send("edge-negative-request-id", -1, 0, "x"))
rows.append(row_send("edge-large-body", 8, 2, "a" * 4096))
rows.append(row_send("edge-id-overflow", 2147483648, 2, "x"))
rows.append(row_read("decode-empty-close", b""))
rows.append(row_read("decode-short-header", b"\x04\x00"))
rows.append(row_read("decode-short-payload", si(12) + sid(1)))
rows.append(row_read("decode-zero-length", si(0)))
rows.append(row_read("decode-negative-length", si(-1)))
rows.append(row_read("decode-minimal-eight", read_packet_bytes(1, 2, b"", b"")))
rows.append(row_read("decode-strip-two", si(12) + sid(1) + sid(2) + b"abcd"))
rows.append(row_read("decode-valid-body", read_packet_bytes(2, 2, b"ok")))
rows.append(row_read("decode-invalid-utf8", read_packet_bytes(1, 2, b"\xff")))
rows.append(row_read("decode-truncated-utf8", read_packet_bytes(1, 2, b"\xc3")))
rows.append(row_read("decode-large-body", read_packet_bytes(8, 2, b"a" * 4096)))
for row in rows:
    print(row)
