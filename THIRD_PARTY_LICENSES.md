# Third-party files in this repository (draft)

| Path | Component | Version | License | What must ship with it |
|---|---|---|---|---|
| `vendor/apexcharts.min.js` | ApexCharts | 3.54.1 | MIT (stated in the file header) | Header comment stays in the file. Add the MIT text below. |
| `vendor/d3.min.js` | D3 | 7.9.0 | ISC (Copyright 2010-2023 Mike Bostock) | The header names the copyright but not the license. Add the ISC text below. |
| `vendor/papaparse.min.js` | Papa Parse | 5.3.0 | MIT (stated in the file header) | Header comment stays in the file. Add the MIT text below. |
| `fonts/source-sans-3-latin-*.woff2` | Source Sans 3 (latin subsets as distributed by Google Fonts) | 400, 600, 700 | SIL Open Font License 1.1, Copyright 2023 Adobe, Reserved Font Name "Source" | `fonts/OFL-Source-Sans-3.txt` is already in the repo and stays next to the fonts. Do not modify or rename the font files. |

## License texts

### MIT License (ApexCharts, Papa Parse)

Copyright (c) 2018-2024 ApexCharts (vendor/apexcharts.min.js)
Copyright (c) Matthew Holt (vendor/papaparse.min.js)  <!-- TODO verify the exact copyright line against the upstream repository -->

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

### ISC License (D3)

Copyright 2010-2023 Mike Bostock (vendor/d3.min.js)

Permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby granted, provided that the above copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

Check the license again before upgrading ApexCharts to a newer major version.
