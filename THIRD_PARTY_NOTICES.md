# Third-party notices

Parts of three MIT-licensed projects appear in this repository's benchmark scripts. Those parts stay under their own
licences, and the all-rights-reserved notice in [LICENSE](LICENSE) does not apply to them. Each project's copyright
and permission notice follows, as it appears in that project's repository (read on 15 December 2026). Full citations
are in [REFERENCES.md](REFERENCES.md).

## SepSolve

- **Where it is used:** `benchmarks/prior_methods/competitors.py`.
  - `sepsolve_highs` is a port of SepSolve's marker selection (`get_markers`, its LP relaxation) to SciPy's HiGHS
    solver.
  - `sepsolve_tuned` repeats SepSolve's own tuning workflow (`optimize_c`).
  - The benchmarks run SepSolve through these two functions.
- **Source:** https://github.com/bborozan/SepSolve

```
MIT License

Copyright (c) 2024 bborozan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## PhenotypeCover

- **Where it is used:** the function `phenotype_cover()` in `benchmarks/cytometry/cyto_outside.py` and
  `benchmarks/spatial_human/human_rivals.py` (`benchmarks/cytometry2/c2_outside.py` imports it).
  - It re-runs the body of `GreedyPC.fit` through the package's own `pairwise_differences`.
  - It leaves out the input check, which calls scikit-learn helpers removed in versions 1.6 to 1.8.
  - Everything else runs through the `phenotype-cover` package itself.
- **Source:** https://github.com/euxhenh/phenotype-cover

The notice below is copied exactly, including the original's typo "A ARTICULAR".

```
Copyright 2022 Euxhen Hasanaj, Carnegie Mellon University

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"),
to deal in the Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, sublicense,
and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A ARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE
OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

## scGeneFit

- **Where it is used:** `benchmarks/atlas/w2_scgenefit.py`.
  - The helper `performance()` is copied from the scGeneFit README (three lines).
  - The file and `benchmarks/atlas/scgenefit_job.py` follow the README's example calls.
  - scGeneFit itself runs through its own package.
- **Source:** https://github.com/solevillar/scGeneFit-python

```
Copyright (c) 2020 Bianca Dumitrascu, Soledad Villar, Dustin Mixon, Barbara Engelhardt

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
