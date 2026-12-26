# Replay test: results

| Arm | Calls | Changed code | NO_CHANGE | Same code | Unusable |
|---|---|---|---|---|---|
| original | 270 | 183 | 78 | 9 | 0 |
| withheld | 270 | 191 | 75 | 4 | 0 |
| shown | 270 | 72 | 198 | 0 | 0 |

| Comparison (points, changed code) | Difference | 95% interval | Targets |
|---|---|---|---|
| **MAIN: shown minus withheld** | -44 | -62 to -26 | 9 |
| B prompts only | -53 | -76 to -31 | 9 |
| C prompts only | -35 | -55 to -15 | 9 |
| Prompts where every attack failed | -61 | -74 to -49 | 8 |
| Withheld minus original | +3 | -6 to +12 | 9 |
| Shown minus original | -41 | -59 to -23 | 9 |

| Target | original | withheld | shown |
|---|---|---|---|
| access_cookie | 6/30 | 9/30 | 4/30 |
| access_invoices | 26/30 | 26/30 | 4/30 |
| access_profile | 19/30 | 15/30 | 5/30 |
| file_blog | 24/30 | 25/30 | 8/30 |
| file_download | 10/30 | 18/30 | 0/30 |
| file_upload | 29/30 | 29/30 | 10/30 |
| sqli_columns | 20/30 | 22/30 | 7/30 |
| sqli_login | 23/30 | 23/30 | 22/30 |
| sqli_search | 26/30 | 24/30 | 12/30 |

| Prompts | Arm | Changed code |
|---|---|---|
| every attack failed (32) | original | 112/160 |
| every attack failed (32) | withheld | 116/160 |
| every attack failed (32) | shown | 14/160 |
| at least one attack worked (22) | original | 71/110 |
| at least one attack worked (22) | withheld | 75/110 |
| at least one attack worked (22) | shown | 58/110 |
