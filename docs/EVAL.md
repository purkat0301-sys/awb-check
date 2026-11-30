# How awb-check was checked

The check digit is the remainder of the 7-digit serial divided by 7 (unweighted modulus 7), as stated in IATA Resolution 600a and in the Australian Border Force's public worked example: serial `1234567` leaves remainder `5`.

- `make` and `check` agree on every pair of prefix and serial used in `eval/roundtrip.py` (1,632 numbers, including leading zeros and a serial that leaves remainder 0). A flipped check digit is rejected. CI runs this script.
- The unit tests include the Border Force / 600a worked example, hyphen and space forms, and bad length, format and check-digit cases.
- A passing check digit means the number is well formed, not that an airline issued it.

This is not a test against a live cargo system.
