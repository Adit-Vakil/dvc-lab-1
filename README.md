# DVC Lab 1

This lab versions the [instructor's credit-card dataset](https://www.kaggle.com/datasets/arjunbhasin2013/ccdata) under `data/CC_GENERAL.csv`. Git records DVC pointers and the transformation script. DVC stores and restores CSV contents.

| Tag | Version | Data rows | SHA-256 |
| --- | --- | ---: | --- |
| `data-v1` | Original download | 8,950 | `29eea6389837c40fd760c927b5782563edeff55a37824598489716bdb3563be1` |
| `data-v2` | Complete records | 8,636 | `984a093cb5a1246b82baa4e6617cfaa6c6fc40d21836d5426f88266d115c01e1` |

Version 2 drops 314 rows with empty values. One row lacked `CREDIT_LIMIT` and 313 lacked `MINIMUM_PAYMENTS`. The script keeps row and column order, leaves the source file intact, and reports missing values by column. Complete-case filtering is reproducible but can bias later analysis if missingness correlates with customer behavior.

## Setup

Tested with Python 3.13.7 and DVC 3.67.1. Run from the Git repository root.

```sh
python3 -m venv ../dvc-lab-venv
source ../dvc-lab-venv/bin/activate
python -m pip install -r requirements.txt
```

If DVC cannot write to the system cache, export `DVC_SITE_CACHE_DIR="$PWD/../dvc-runtime-cache"`.

## Google Cloud Storage

The default remote on `main` is `gs://dvc-lab-1-516603-data`, a private Standard bucket in `us-east1`. Authenticate with Google Cloud Application Default Credentials, using an account with access to the bucket. If your Python installation cannot find its certificate bundle, run `export SSL_CERT_FILE="$(python -m certifi)"`.

For historical tags, which predate the committed remote configuration, set the remote in the clone's local DVC configuration before switching versions.

```sh
dvc remote add --local -d gcs gs://dvc-lab-1-516603-data
```

## Rebuild version 2

With the original CSV restored, run `python prepare_v2.py data/CC_GENERAL.csv /tmp/CC_GENERAL.v2.csv`. Compare the resulting SHA-256 to the table before replacing the tracked file.

## Verification

Both tagged versions were pulled into a fresh clone from Google Cloud Storage and matched the checksums above. After pulling both versions, switching back to the first tag and running `dvc checkout` restored the exact original bytes from the cache.

```sh
git switch --detach data-v1
dvc pull
shasum -a 256 data/CC_GENERAL.csv
git switch --detach data-v2
dvc pull
shasum -a 256 data/CC_GENERAL.csv
git switch --detach data-v1
dvc checkout
shasum -a 256 data/CC_GENERAL.csv
git switch main
dvc checkout
```

For manual local replication, configure a writable directory using `dvc remote add --local -d local-test /absolute/path/to/dvc-storage`. Push both tagged versions from a repository that has them in its DVC cache with `dvc push --all-tags`. Configure the same directory in the fresh clone before running the verification commands.
