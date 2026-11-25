# Planted venue profile for check_portability.py --self-test (profile schema)

The self-test runs the profile-schema check on this file: its parameter table lacks keys the
template requires, so the heading line must be reported. Keys the template marks "data venue
only" are absent too and must not be reported (checked by hand: they carry no expect mark).

## Venue-tunable parameters <!-- expect: profile_key_missing -->

| Key | Value | Source / count |
|---|---|---|
| `abstract_words` | 200 (range 150–200) | 6/6 |
| `title_norms` | free variable | |

## History <!-- expect: none -->
