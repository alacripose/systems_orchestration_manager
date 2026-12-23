#!/usr/bin/env python3
"""Read the desk stream over TLS: report identity, then read the transcript back."""
import json
import socket
import ssl
import sys

SENT_DIGEST = "blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183"


def main():
    host, port = sys.argv[1], int(sys.argv[2])
    ca, cert, key = sys.argv[3], sys.argv[4], sys.argv[5]
    ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=ca)
    ctx.load_cert_chain(certfile=cert, keyfile=key)
    raw = socket.create_connection((host, port), timeout=10)
    peer = raw.getpeername()
    tls = ctx.wrap_socket(raw, server_hostname=host)
    peer_cert = tls.getpeercert()
    identity = {
        "socket_peer": "%s:%s" % (peer[0], peer[1]),
        "tls_version": tls.version(),
        "cipher": tls.cipher()[0] if tls.cipher() else "",
        "peer_subject": peer_cert.get("subject"),
        "peer_issuer": peer_cert.get("issuer"),
        "peer_san": peer_cert.get("subjectAltName"),
        "verified": True,
    }
    request = {"stream": True, "method": "lifestream_read", "params": {"limit": 5}}
    tls.sendall((json.dumps(request) + "\n").encode("utf-8"))
    data = b""
    while b"\n" not in data:
        chunk = tls.recv(65536)
        if not chunk:
            break
        data += chunk
    line = data.split(b"\n", 1)[0].decode("utf-8")
    frame = json.loads(line)
    body = frame.get("body", {})
    transcript = body.get("transcript", {})
    rows = transcript.get("messages", [])
    matches = [row for row in rows if row.get("from") == "Ember" and row.get("digest") == SENT_DIGEST]
    out = {
        "held": bool(body.get("held")),
        "identity": identity,
        "read_frame_digest": frame.get("digest"),
        "read_frame_sequence": frame.get("sequence"),
        "read_frame_session": frame.get("session_id"),
        "read_frame_signers": frame.get("signers"),
        "read_frame_signature_count": len(frame.get("signatures", [])),
        "read_frame_body_held": body.get("held"),
        "transcript_total_lines": transcript.get("total_lines"),
        "transcript_file_digest": transcript.get("file_digest"),
        "ember_message": matches[-1] if matches else None,
        "ember_message_matches_send": bool(matches),
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    tls.close()
    return 0 if out["held"] and out["ember_message_matches_send"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
