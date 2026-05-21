# Thesis screening prototype

This project implements a Python prototype for evaluating defective turbocharger parts against VAT pathways.

## Inputs
- defect attribute mapping CSV
- VAT capability mapping CSV
- attribute categorization CSV
- screening logic tables

## Current scope
- row-level matching
- criterion aggregation:
  - Technical Fit
  - Functional Recovery Potential
  - Industrial Practicality
- VAT result:
  - Pass
  - Conditional pass
  - Fail
- recycle fallback if all VATs fail

## Not included yet
- full post-VAT judgment automation
- final circular strategy enabler logic

## CSV upload sheet summary

This repository also includes a small Python-only CSV upload page that counts:
- rows in the uploaded CSV
- columns present in the uploaded CSV
- total cells, calculated as rows multiplied by columns

Run it locally with:

```bash
python3 csv_upload_app.py
```

Then open http://127.0.0.1:8000 and upload a UTF-8 CSV file.

Run tests with:

```bash
python3 -m unittest
```
