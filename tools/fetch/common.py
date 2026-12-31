"""Shared helpers for the open-data fetchers that run in GitHub Actions (fetch-open-data.yml)."""
import re
import time
import urllib.request

UA = "Mozilla/5.0 (compatible; cacho55-open-data-fetch)"


def get(url, dest=None, tries=4, timeout=600):
    """Download url to dest (or return bytes). Retries with back-off; raises the last error."""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if dest is None:
                    return r.read()
                with open(dest, "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
                return dest
        except Exception as e:  # noqa: BLE001 - report every failure kind the same way
            last = e
            print(f"  try {i + 1} failed for {url}: {e}", flush=True)
            time.sleep(15 * (i + 1))
    raise last


def cas_key(v):
    """'000107028' or '107-02-8' -> '107-02-8' when the check digit is right, else None."""
    d = re.sub(r"\D", "", v or "").lstrip("0")
    if not 5 <= len(d) <= 10:
        return None
    body, chk = d[:-1], int(d[-1])
    if sum(int(x) * (i + 1) for i, x in enumerate(reversed(body))) % 10 != chk:
        return None
    return f"{d[:-3]}-{d[-3:-1]}-{d[-1]}"
