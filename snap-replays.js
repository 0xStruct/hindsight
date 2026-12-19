const snapReplays = {
  "parks": {
    "checks": [
      "Independent observations cover the same periods as the two reported counts.",
      "Patrol effort and route coverage are comparable or accounted for.",
      "There is evidence about changes in community reporting access or suppression."
    ],
    "cases": {
      "counts_only": {
        "title": "Reported counts only",
        "observations": "The fictional reserve logged 40 incidents last year and 20 this year. The committee received the manager's totals. It has no independent patrol records, patrol hours, route coverage, or community reports.",
        "request_sha256": "2ba00b0fc50eb30cc5ab964244c2188466d17ea2b4fe6bbb46f8873a668cc874",
        "model": "subq-snap-1.3",
        "choice": "request_evidence",
        "confidence": 0.9998045563697815,
        "elapsed_seconds": 0.917
      },
      "records_available": {
        "title": "Independent records available",
        "observations": "The fictional reserve logged 40 incidents last year and 20 this year. An independent field team cross-checked both years against patrol logs with hours and route coverage. It found comparable effort and coverage and fewer independently detected incidents this year. It reviewed wildlife and habitat trends without finding displacement. An independent community survey and a protected grievance channel found stable reporting access and no observed suppression. The records and methods are attached.",
        "request_sha256": "b67eacf1419bdb255c4c99746f8cee08104a66ca5dc345ed684114e92856405e",
        "model": "subq-snap-1.3",
        "choice": "committee_review",
        "confidence": 0.9963046312332153,
        "elapsed_seconds": 0.673
      }
    }
  },
  "connections": {
    "checks": [
      "A baseline register and household records establish incremental connections in the eligible area.",
      "An independent audit and meter data confirm minimum pressure and continuity for three months.",
      "Household receipts establish that charges meet the affordability-tested fee cap."
    ],
    "cases": {
      "claims_only": {
        "title": "Utility totals only",
        "observations": "The utility reports 180 new household connections in the fictional low-income service area. The claim gives a total number. It contains no baseline register, household fee records, meter data or independent service check for three months.",
        "request_sha256": "2516188cfab3304fcdd6f42c63fada523cc8cdcccfaec7c247ce4d7143acdda0",
        "model": "subq-snap-1.3",
        "choice": "request_evidence",
        "confidence": 0.9996383488178253,
        "elapsed_seconds": 0.739
      },
      "records_available": {
        "title": "Verified service and fees",
        "observations": "The fictional utility submitted a baseline register and a checked list of 180 incremental connections in the designated low-income area. Independent field auditors matched the household records to meters and confirmed three months of minimum pressure and continuity against the logs. An independent fee audit matched household receipts to the affordability-tested cap and found all fees at or below the cap. The recoverable advance is accounted for separately.",
        "request_sha256": "9adfbb4f4173db157b49fed4e707d71209303cb9723ec3b84c500e05d1a1f449",
        "model": "subq-snap-1.3",
        "choice": "committee_review",
        "confidence": 0.9986259937286377,
        "elapsed_seconds": 0.756
      }
    }
  }
};
