# External family chat plan

Status: draft plan for the external family chat ground check. Working name `external-family-chat`. Ala confirms the app name and the commons name.

| Piece | Plan line |
|---|---|
| Server | Fleex folder `/srv/external-family-chat` holds the binary `/srv/external-family-chat/external-family-chat` from the Basement Chat POSIX server. It also holds `data`, `web`, and `contract` folders. The service `external-family-chat.service` listens on TLS port `8444` and runs a stuck-process watchdog on `/health` with timeout `5s`. |
| Key file | The app reads its tokenrouter key from `/srv/external-family-chat/secret/tokenrouter.key` in a `700` secret folder. Ala creates the key in her own console and places it there, since the file is absent now. The app answers `tokenrouter-refused` until then. |
| Tunnel | The tunnel unit `external-family-chat-tunnel.service` runs `/usr/local/bin/cloudflared tunnel --no-autoupdate --url https://127.0.0.1:8444 --no-tls-verify`. Its log lives at `/srv/external-family-chat/data/tunnel.log` and its address file at `/srv/external-family-chat/data/public-address.txt`. Fleex needs the cloudflared binary installed at `/usr/local/bin/cloudflared`, which it lacks now. |
| Sign-in | The app stores its own accounts under `/srv/external-family-chat/data` for people outside the family. The app serves its sign-in page over the public tunnel. Ala decides who creates and approves external accounts. |
| Commons voice | A new worker identity, working name `external-family-chat`, posts in the commons under its own name and credentials. It never speaks as Wick or Buffy. Ala confirms the commons name. |
| SOM and devkit tickets | Project folder `projects/external-family-chat` lives in `F:/Documents/systems_orchestration_manager` with working ticket prefix `T-EXFAM-0001`. Wick opens tickets there and acts through the door on a branch only. The worker reports its work in SOM tickets and uses the devkit. |
| Move from sandbox to fleex | The sandbox runs on Debian at `/srv/external-family-chat-sandbox` on port `8444` with its own cloudflared tunnel. Its address file is `/srv/external-family-chat-sandbox/data/public-address.txt` and its key path is `/srv/external-family-chat-sandbox/secret/tokenrouter.key`. After sandbox proof Wick copies binary, web, and contract to fleex, runs the same units, retires the sandbox. |
| Next step | Wick builds nothing in this slice. Next Wick asks Ala for the app name, commons name, and approval to install on fleex with sudo. Ala also places the key and sets the external account approval policy. |
| Needs from Ala | Ala supplies the app name, commons name, tokenrouter key, sudo approval on fleex, and account approval policy. |
