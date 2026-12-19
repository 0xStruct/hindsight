const snapReplays = {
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
};
