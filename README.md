# Samsung TV hosts blocklist

The `hosts` file follows the standard [StevenBlack hosts list](https://github.com/StevenBlack/hosts), excluding hostnames containing `samsung` (case-insensitive) for the TV group. The header records the exact upstream commit. This exception does not guarantee every TV application will work; other hostnames may also be required.

A GitHub Actions workflow checks for updates daily and commits validated changes to `main`. Pi-hole must separately refresh its gravity database to download the updated file. Run `python3 scripts/refresh_hosts.py` to refresh locally and `python3 -m unittest discover -s tests` to run the validation tests.
