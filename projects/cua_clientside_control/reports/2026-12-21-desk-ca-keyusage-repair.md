# Desk CA key-usage repair `2026-12-21`

```text
Ticket: T-BUFFY-0013
```

## Fault

The family desk CA certificate had no key usage extension.
OpenSSL refused the chain during the Debian client CA check.
The Debian client printed:

```text
ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: CA cert does not include key usage extension (_ssl.c:1029)
```

## Repair

Ruan generated a new family desk CA on the Debian host with OpenSSL.
The new CA carries critical key usage for certificate signing and CRL signing.
Ruan reissued the desk server certificate under the new CA.

The server certificate carries server authentication and the desk address list.
Ruan reissued the desk client certificate under the new CA.
The client certificate carries client authentication.

Ruan installed the new CA, the server certificate, and the client certificate in the office paths.
Ruan also installed the same files in the Debian client paths.

Ruan restarted the desk stream task so the desk serves the new certificate.

```text
task name Ruan-desk-stream-8842
```

## New material

```text
ca.pem blake3:ede84dd3e98e2b181c9912c4528b08b73f69f69ee05e0b30d0b6a7da4e813046 1497 bytes
desktop.pem blake3:001128b554f6b8a205edcd15e6f6af096bb77a2cd0d20b5560e2259621b0afac 1399 bytes
desk-client.pem blake3:64efb74cf7de9c3c321188b5f56d808a0e4c66ae579f3ccf71a82b91c354d98a 1350 bytes
ca.key blake3:5b5c831a4e37f8c9b88a6f811d27e7a900bdb7377bdf48332e7446dbe8c966da 2484 bytes
desktop.key blake3:ea948bd14cb088465ab0b377aec0eee0141404fd32307c74ebba07085bf7f5e4 1704 bytes
desk-client.key blake3:4bcc85903a55a44f94877a9c2900ab386bcdab26298cd4b19def5967cb7dfb13 1704 bytes
```

OpenSSL strict verification held for both leaf certificates:

```text
/home/alacrity/buffy-duty/new-certs-2026-12-21/desktop.pem: OK
/home/alacrity/buffy-duty/new-certs-2026-12-21/desk-client.pem: OK
```

Certificate fields:

```text
CA CN=family-desk-ca keyUsage=critical,keyCertSign,cRLSign basicConstraints=critical,CA:TRUE
server CN=family-desk keyUsage=critical,digitalSignature,keyEncipherment extendedKeyUsage=serverAuth
server SAN=DNS:localhost,IP:127.0.0.1,IP:172.25.64.1,IP:192.168.0.2
client CN=family-desk-client keyUsage=critical,digitalSignature extendedKeyUsage=clientAuth
valid Dec 21 13:42:27 2026 GMT to Dec 18 13:42:27 2036 GMT
```

## Old files kept

Ruan kept every old office certificate file at the office certificate folder with the pre-repair suffix.
Ruan wrote the digest manifest in that folder.
Ruan kept the three old Debian client files at the Debian client folder with the same suffix.

Ruan wrote the Debian digest manifest in that folder.
Ruan read every archived copy back through the door and matched each digest to the manifest.

```text
office suffix.pre-keyusage-2026-12-21
office manifest keys/certs/PRE-KEYUSAGE-DIGESTS-2026-12-21.txt
office digest blake3:f0466d514ed93c2024d873416c8a08765924f42cb72f80a201037f0c14fb6758 1429 bytes
debian manifest /home/alacrity/buffy-duty/PRE-KEYUSAGE-DIGESTS-2026-12-21.txt
debian digest blake3:88f254b49b895e14c0aab415ad228534553181761e4e8a2e055c1e7be7b2c52a 540 bytes
office archive ten copies, every digest matches
debian archive three copies, every digest matches
```

## Debian client proof

Ruan ran the real Debian client through door `debian-run`:

```text
command /usr/bin/python3 /home/alacrity/buffy-duty/marlowe-lifestream.py "Marlowe connection check from the Debian app store after the key-usage CA repair."
host 192.168.0.15
exit 0
held true
```

The door verified the run receipt: `9370a8caad5039afdd35ff9d2ee7cb9ddc6a77af8598e27e1bfe09733af00a2f signed by 2 distinct keys`.
The stdout digest was `blake3:5ee86b40ae008c1d4e53803307ae105644007e4f6190e7bd849fcc54618a8ed9`.

The client received this reply frame:

```text
sequence 1
frame digest blake3:c10c15080d4d1cf6ff132b5f9f094ad43ff6455bbc2170c0db2db5fbef7b62bb
recomputed body blake3:c10c15080d4d1cf6ff132b5f9f094ad43ff6455bbc2170c0db2db5fbef7b62bb
body held=true detail=Marlowe to everyone bytes=236 message_digest=blake3:68f87c5f5916a7facc0828decf3de90ac926401a5e7759894e20241b0c8b7d37
signers ae59307c8c6eb42c0ed8055a9cb4106f1bccf2067fbc7dc759ed31cf16deb1bf
 0d16948f55aa8d8016f8f1175f2f34bd7963d9ae3c9799730dfcd5466234314b
signatures 2
```

The door verified the reply frame envelope with both keys:

```text
envelope 51d6fb9b43bf63192bf698a50768cfb928835b7b6551f227f0e1b2ccb452daca
verdict signed by 2 distinct keys
```

Ruan placed the raw proof files in the same folder:

```text
T-BUFFY-0013-marlowe-client-result.json
T-BUFFY-0013-marlowe-reply-frame-envelope.json
```

## Other clients measured

Ruan found old copies at three Debian root paths and at the civilians certificate folder.
Ruan left those copies untouched.
Ruan measured no listener on the old turnstore port and no running turnstore process.

```text
/root/desk-ca.pem
/root/turn-ca.pem
/root/desk-client.pem
F:/Documents/civilians/keys/certs/
measured port 9443 closed
```

No script in the checked roots referenced its old client certificate.
No live out-of-reach family client broke.

## Restart

Windows cancelled the UAC prompt.
The scheduled task runs as the current desktop user.
Ruan stopped and started the desk stream task with the scheduled task tool without elevation.

The task returned to running state.
The desk listener bound its old address again with a new process.
The task log again showed the encrypted signed-frame desk line.

```text
task Ruan-desk-stream-8842
address 192.168.0.2:8842
log line TLS desk on 192.168.0.2:8842 (encrypted. signed frames. a peer with no family certificate is refused by name)
```

## Restore

To restore the old set, copy each pre-repair backup over its original name in the office certificate folder.
Copy the three Debian backups over their original names in the Debian client folder.
Then restart the desk stream task.

```text
office backups keys/certs/*.pre-keyusage-2026-12-21
debian backups /home/alacrity/buffy-duty/*.pre-keyusage-2026-12-21
task Ruan-desk-stream-8842
manifests every old digest
```

## Fresh handshake proof

Ruan opened a fresh mutual TLS handshake from the Debian host through the door.
The handshake ran on the repair date.
The command used the new Debian client certificate, key, and CA file.

It connected to the desk endpoint with server name `localhost`.
OpenSSL verified the server chain with return code zero.
The peer presented the new desk server certificate.

```text
date 2026-12-21
time about 14:32 UTC
host 192.168.0.15
endpoint 192.168.0.2:8842
protocol TLSv1.3
cipher TLS_AES_256_GCM_SHA384
subject CN=family-desk
issuer CN=family-desk-ca
serial 64E483A33095BD297F5FE6645C449B90F5D53747
old serial 5B4808F0B0CB8E69E712229006C29859652AEA20
fingerprint256 38:44:D4:0B:66:E5:54:E7:8E:4F:5C:37:69:56:2D:E0:ED:10:D0:81:CF:6A:B3:F8:55:61:81:F4:20:26:92:69
validFrom Dec 21 13:42:27 2026 GMT
validTo Dec 18 13:42:27 2036 GMT
verify Verification: OK
return code Verify return code: 0 (ok)
stdout digest blake3:5700933fa5713f0f89cb927ce545b597a2044b10754c428fa4fea809ed6660e8
receipt held true signed by 2 distinct keys
```

The presented serial matches the new server certificate in `keys/certs/desktop.pem`.
The old archived server certificate has a different serial.
The presented serial is the new server certificate, not the old one.

Ruan also tested both directions with fresh connections.
The client accepted the server certificate with the new CA file.
The server accepted the Ruan client certificate in a fresh lifestream call.

That call posted over TLS and returned a verified reply frame signed by two keys.
The earlier Marlowe client call also held with a verified frame.
The measured handshake above proves what the running listener presents now.

## Lifestream stream call

Ruan signed into the lifestream with the new client certificate.
The door stream call returned a verified reply frame.

```text
route lifestream
member ruan
address 192.168.0.2:8842
tls true
to everyone
message digest blake3:b6553d9159f093525b1a61f8fa6b310e307a8a8bf91c368dd4903e689afd461e
reply frame blake3:02442393240ce40c5124756e882c1ebc2d48f85c2e52df948acdc8eeca8d74e2
frame verified 6eba1484835b55d38df8538dc065e48e634d2f1b5c0950e01bfce23d9563df2f signed by 2 distinct keys
```

## Free space

Ruan measured `F:` free space through the door with a small build artifact.
The artifact ran through the door in the Ruan build folder.
No deletion or large test file entered the tree.

```text
path F:/
available bytes 1136353280
available GiB 1.058311462
available GB 1.13635328
total bytes 249304182784
total GiB 232.182613373
stdout digest blake3:7c5d8a4222117e35d2fb49720200df8e734c4a1443ea4ef99ad61cd2fda0c14d
```

## Fresh handshake rule

Ruan applied the fresh handshake rule to this repair.
Installed files alone do not prove a reload.
A certificate swap requires a fresh handshake and a certificate read from the peer.

Both directions must pass: the server accepts the client, and the client accepts the server.
An overlap bundle keeps old and new trust during a swap.
One side switches at a time, with fresh handshake proof each time.

The old CA retires only after fresh connections pass in both directions and Buffy says retire.
The old certificate archives remain in place for overlap and restore.
The old CA is not retired in this turn.

## Branch proof files

Ruan added the manifests and raw proof to the branch reports folder.
Ruan added the ticket rows in a branch reports file.

```text
source office manifest digest blake3:f0466d514ed93c2024d873416c8a08765924f42cb72f80a201037f0c14fb6758 1429 bytes
branch office manifest 2026-12-21-desk-ca-pre-keyusage-office-manifest.md
source debian manifest digest blake3:88f254b49b895e14c0aab415ad228534553181761e4e8a2e055c1e7be7b2c52a 540 bytes
branch debian manifest 2026-12-21-desk-ca-pre-keyusage-debian-manifest.md
T-BUFFY-0013-debian-handshake.json
T-BUFFY-0013-debian-handshake-parsed.json
T-BUFFY-0013-lifestream-result.json
T-BUFFY-0013-diskfree-run.json
2026-12-21-T-BUFFY-0013-ticket-rows.md
```

The family prose writer ran before the gate.
