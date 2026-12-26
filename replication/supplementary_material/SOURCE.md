# Source record for S2 File

The authors obtained Stack Overflow data from the [Internet Archive Stack Exchange collection](https://archive.org/download/stackexchange) and converted XML to CSV. Posts supply the activity histories. The user creation file supports registration-based sensitivity checks.

The [collection manifest](https://archive.org/download/stackexchange/stackexchange_files.xml) lists the following compressed files. Dates describe the archive listings. The original acquisition date and exact local archive version remain unverified.

File | Listing date | Bytes | SHA-1 in the public manifest
---|---|---:|---
stackoverflow.com-Posts.7z | 7 April 2024 | 23026928274 | ea0b89fea1848593028a368b2bea046df9e835ef
stackoverflow.com-Users.7z | 6 April 2024 | 990180949 | 0350c00079e9a3473d5aae863cbaa7e93408c735

Compare each original compressed file with its own listed byte count and 40-character hexadecimal SHA-1 for historical identification. A discrepancy warrants checking the file version. For the processed CSVs compare the 64-character SHA-256 values in [checksums.txt](checksums.txt) only with the corresponding CSVs. A CSV and a compressed archive have different byte representations.

The posts log records 59,819,048 rows. Excluding 113,621 other post types leaves 24,101,803 questions and 35,603,624 answers through 31 March 2024. These counts check the conversion but cannot establish a download date. The revision used the processed files. It did not repeat extraction from the public archives.

