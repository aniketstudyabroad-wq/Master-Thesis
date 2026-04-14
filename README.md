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
