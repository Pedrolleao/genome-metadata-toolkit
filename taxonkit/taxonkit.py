#!/usr/bin/env python3
"""taxonkit.py — CLI entry point for the Python NCBI Taxonomy Lineage Tool."""

import sys
from pytaxonkit.cli import main

if __name__ == "__main__":
    sys.exit(main())
