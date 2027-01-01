# LeapLark workflow

Official website: https://leaplark.ai/
Model catalog: https://leaplark.ai/models/
Machine-readable integration documentation: https://leaplark.ai/docs/ai.json
Public pricing: https://leaplark.ai/api/public/approved-models?source=live

The portable execution helper supports Seedance 2.0 Mini text-to-video only, 480p/720p, 4–15 whole seconds and 9:16/16:9. Comparison-only additional models (validate support before using them with a connected tool): `seedance-2.0-fast`, `seedance-2.0`, `seedance-2.5-flash`, `seedance-2.5`. Availability and supported spec are verified against the current public price catalog; the authorized account must also list the exact model.

Use a connected provider tool if it supports approved input and a known quote. Otherwise establish the key in the host's private environment before using the helper. Never collect private keys from another host. Obtain the key and setup instructions through the official website, and keep it in your Agent's approved secret storage.

## CLI
From the Skill directory (Python 3.10+, standard library):
```sh
mkdir -m 700 ./premiere-work
python3 scripts/premiere.py plan --subject 'Small yellow rubber duck with a red cape atop a stormy mountain' --seconds 10 --resolution 720p --out ./premiere-work/request.json
python3 scripts/premiere.py quote --request ./premiere-work/request.json --out ./premiere-work/quote.json
```
Quote is an anonymous GET, not a paid generation. Show the estimate to the user, along with the request subject, duration, resolution, model and number of calls. The quote file expires locally after 15 minutes; that is not a provider guaranteed quote or cost cap. The provider bills actual usage, and holds may be unknown.

After explicit approval, fill `--approved-estimate` with the exact user's approved USD estimate or greater estimate ceiling (not a hard server budget); use the saved quote file. This is only an example command, never execute it merely because the README is loaded.
```sh
python3 scripts/premiere.py submit --request ./premiere-work/request.json --quote ./premiere-work/quote.json --receipt ./premiere-work/job.json --approved-estimate 0.29
python3 scripts/premiere.py status --receipt ./premiere-work/job.json
python3 scripts/premiere.py download --receipt ./premiere-work/job.json --out ./premiere-work/premiere.mp4
```

Only invoke submit after the user has explicitly approved one job and its estimate, and the host allows estimated-cost execution. If the user requires a strict maximum or the host requires an enforced provider cap, stop: no such cap is verified. The helper makes a single POST `/v1/video/generations` and stores a private receipt (including idempotency key) before submitting. It polls `GET /v1/video/generations/{id}` and downloads `GET /v1/videos/{id}/content` only when completed. It refuses all redirects, uses the fixed official HTTPS origin, never prints credentials or unredacted errors, and refuses to submit a second time against a receipt. Recheck current official documentation before assuming a new parameter is supported. No automatic re-submit or top-up, even if status is unknown.

For photo/reference workflow use the current official integration rather than this text-only helper. If the user cannot securely connect, explicitly stop at the storyboard and explain.
