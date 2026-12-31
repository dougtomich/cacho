# Open-data fetch log

Run 52987564817 at 2026-12-31T15:09Z on c752fc4

- EPA TRI: success
- CEPII BACI: failure

## TRI output (last 40 lines)
```
TRI: trying https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/2025_US/csv
TRI 2025: 127 columns; matched {'cas': 39, 'chem': 36, 'fac': 3, 'city': 5, 'st': 7, 'parent': 14, 'trifd': 1, 'year': 0}
TRI 2025: 53775 facility-chemical rows (22678 without a CAS number) -> /home/runner/work/cacho/cacho/data/tri/tri-2025.json
```
## BACI output (last 40 lines)
```
  try 1 failed for https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html: HTTP Error 403: Forbidden
  try 2 failed for https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html: HTTP Error 403: Forbidden
  try 3 failed for https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html: HTTP Error 403: Forbidden
Traceback (most recent call last):
  File "/home/runner/work/cacho/cacho/tools/fetch/baci.py", line 97, in <module>
    main()
  File "/home/runner/work/cacho/cacho/tools/fetch/baci.py", line 44, in main
    url = find_zip()
          ^^^^^^^^^^
  File "/home/runner/work/cacho/cacho/tools/fetch/baci.py", line 29, in find_zip
    html = get(DOC, tries=3).decode("utf-8", errors="replace")
           ^^^^^^^^^^^^^^^^^
  File "/home/runner/work/cacho/cacho/tools/fetch/common.py", line 29, in get
    raise last
  File "/home/runner/work/cacho/cacho/tools/fetch/common.py", line 15, in get
    with urllib.request.urlopen(req, timeout=timeout) as r:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/urllib/request.py", line 215, in urlopen
    return opener.open(url, data, timeout)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/urllib/request.py", line 521, in open
    response = meth(req, response)
               ^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/urllib/request.py", line 630, in http_response
    response = self.parent.error(
               ^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/urllib/request.py", line 559, in error
    return self._call_chain(*args)
           ^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/urllib/request.py", line 492, in _call_chain
    result = func(*args)
             ^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/urllib/request.py", line 639, in http_error_default
    raise HTTPError(req.full_url, code, msg, hdrs, fp)
urllib.error.HTTPError: HTTP Error 403: Forbidden
```
