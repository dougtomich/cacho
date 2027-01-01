# Open-data fetch log

Run 53150111505 at 2027-01-01T14:14Z on 4756244

- EPA TRI: success
- CEPII BACI: success

## TRI output (last 40 lines)
```
TRI: trying https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/2026_US/csv
  try 1 failed for https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/2026_US/csv: HTTP Error 404: NOT FOUND
  try 2 failed for https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/2026_US/csv: HTTP Error 404: NOT FOUND
  not available: HTTP Error 404: NOT FOUND
TRI: trying https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/2025_US/csv
TRI 2025: 127 columns; matched {'cas': 39, 'chem': 36, 'fac': 3, 'city': 5, 'st': 7, 'parent': 14, 'trifd': 1, 'year': 0}
TRI 2025: 53775 facility-chemical rows (22678 without a CAS number) -> /home/runner/work/cacho/cacho/data/tri/tri-2025.json
```
## BACI output (last 40 lines)
```
BACI: downloading https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS22_V202601.zip
BACI zip holds: ['BACI_HS22_Y2022_V202601.csv', 'BACI_HS22_Y2023_V202601.csv', 'BACI_HS22_Y2024_V202601.csv', 'product_codes_HS22_V202601.csv', 'country_codes_V202601.csv', 'Readme.txt']
BACI 2024: 1407565 chemical-chapter flows, 927 HS6 codes -> /home/runner/work/cacho/cacho/data/baci
```
