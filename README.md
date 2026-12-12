# Signals

Independent analysis of published research coauthored by Douglas Barthold. The original paper and comparison sources are linked in the reports. These are exploratory research notes, without author endorsement or peer review.

Download and open `Report.html` and `Extension/Report.html` in a browser. The HTML snapshots omit the optional films. The [combined brief](https://federicov.github.io/barthold/) includes the other four studies.

## Reproduction

Use Python 3.12 from the repository root. Check the plans before recomputing estimates. Their hashes are local integrity checks only.

```bash
python3 study.py
cd Extension
python3 -m pip install numpy==2.5.2 scipy==1.18.1
python3 analysis.py
python3 report.py
```

The additional study folder documents design choices and limitations. Reports contain manually written interpretations, so review the text if changing any input. To rebuild the original report with a film, run film.py and then report.py at the root with Pillow, NumPy, FFmpeg, g++ with OpenMP, and DejaVu fonts available. Source datasets retain their original terms.
