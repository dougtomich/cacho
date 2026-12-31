# Open-data fetch log

Run 52987183144 at 2026-12-31T15:06Z on fe1a48a

- EPA TRI: success
- CEPII BACI: success

## TRI output (last 40 lines)
```
TRI: trying https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/2025_US/csv
TRI 2025: 127 columns; matched {'cas': 39, 'chem': 36, 'fac': 3, 'city': 5, 'st': 7, 'parent': 14, 'trifd': 1, 'year': 0}
TRI 2025: 53775 facility-chemical rows (22678 without a CAS number) -> /home/runner/work/cacho/cacho/data/tri/tri-2025.json
```
## BACI output (last 40 lines)
```
BACI: downloading https://www.cepii.fr/DATA_DOWNLOAD/baci/legacy/202401/BACI_HS22_V202401.zip
BACI zip holds: ['BACI_HS22_Y2022_V202401.csv', 'product_codes_HS22_V202401.csv', 'country_codes_V202401.csv', 'Readme.txt']
BACI 2022: 1361947 chemical-chapter flows, 927 HS6 codes -> /home/runner/work/cacho/cacho/data/baci
```
