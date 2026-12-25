# Dataset Source Inventory

The raw and downloaded datasets must remain under ignored directories. This project does not commit datasets.

| Dataset | Official source | Direct download used | Accessed/expected labels |
|---|---|---|---|
| SMS Spam Collection | https://archive.ics.uci.edu/dataset/228/sms+spam+collection | https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip | Text plus `ham` or `spam` |
| PhiUSIIL Phishing URL | https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset | https://archive.ics.uci.edu/static/public/967/data.csv | URL plus integer `label`; inspect the dataset's label convention before training |
| Tranco top-domain list | https://tranco-list.eu/ | https://tranco-list.eu/top-1m.csv.zip | Rank plus registrable-style domain; treated only as noisy benign examples |

## Download and schema verification policy

- `scripts/download_data.py` downloads files, records SHA-256 hashes, and writes `backend/data/raw/download_metadata.json`.
- `scripts/prepare_data.py` will inspect and normalize schemas.
- PhiUSIIL contains many derived and webpage-dependent columns. Training will use only the raw URL and lexical features derived from it.
- Tranco domains are not guarantees of safety. They are a convenience source for benign URL examples and have known historical and ranking limitations.
- Official UCI and Tranco sources and pages must be consulted again when versions or URLs change.

## License and attribution status

- UCI SMS Spam Collection: UCI metadata reports DOI `10.24432/C5CC84`; the original corpus is a public research collection assembled from sources described on the UCI dataset page. Review UCI's current terms and retain original/source attribution before redistribution.
- PhiUSIIL: UCI metadata reports DOI `10.1016/j.cose.2023.103545`; data use is governed by UCI's current terms and the introductory paper. Review and document the exact terms before redistribution.
- Tranco: the list combines several ranking providers with different terms, including a CC BY 3.0 component and a CC BY-SA 4.0 component. The data is used only for project research and attribution links are retained in this repository.

The download script records the source URL and fetch date but does not claim a license unless a machine-readable license field is actually observed.
