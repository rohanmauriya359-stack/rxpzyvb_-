# rxpn

An offline expense tracker for Indian rupees. Python 3.11+ with SQLite is all you need.
Amounts are stored as integer paise to avoid rounding errors.

## जल्दी शुरू करें

फ़ोल्डर में टर्मिनल खोलें और ये कमांड चलाएँ। Windows पर आप python3 की जगह py लिख सकते हैं।

```sh
python3 rxpn.py add 45.50 Food --date 2026-12-01
python3 rxpn.py add 30 Metro --date 2026-12-02
python3 rxpn.py list
python3 rxpn.py summary --month 2026-12
python3 rxpn.py export december.csv --month 2026-12
```

On a fresh database the summary shows

```text
Food  INR 45.50
Metro  INR 30.00
Total  INR 75.50
```

Omit --date to use today. Omit --month to include all dates.
Quote categories with spaces. To permanently remove an entry, check its ID
with list and run `python3 rxpn.py delete 1` with the correct ID.

## Local data

The database is stored at ~/.rxpn.sqlite3. Set RXPN_DB to choose another path.
Data is unencrypted. Keep database files and CSV exports private.
Export uses a new file and refuses to overwrite existing files.

## Tests

Run `python3 -m unittest -v` from this directory. Tests use a temporary database.
