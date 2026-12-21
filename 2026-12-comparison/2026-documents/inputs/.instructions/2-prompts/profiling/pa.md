# Partnership Agreement

## Profile Definition

A partnership-agreement selection reference, read alongside the shared brief. These expectations apply where the agreement addresses them; they are not a checklist of clauses every agreement must contain.

### Summary properties

- **Partnership:** the partnership's name.
- **Dated:** the agreement's date, and the dates of the agreement it restates and of each amendment it contains.
- **General Partner:** the name, with the percentage the document states.
- **Limited Partners:** each limited partner, with the percentage the document states.

### What advisors look for

- **Partnership and partners.** The partnership and its purpose, its agreement dates and each amendment or restatement with what it changed; the general and limited partners with their interests.
- **Control.** The general partner's authority and its limits, what needs the limited partners' consent, and how a general partner is removed or replaced; the general partner's compensation.
- **Economics.** Capital contributions and accounts; how profits and losses are allocated; distributions, including tax distributions.
- **Transfer and succession.** Restrictions on transfer and permitted transfers; when a transferee becomes a substitute partner or remains an assignee with economic rights only; what happens on a partner's death, bankruptcy, divorce or other involuntary transfer — who may buy, in what order, at what price and on what terms, and any life insurance that funds a purchase.
- **Term and dissolution.** Duration, dissolution events and how assets are distributed on liquidation.

### What can stay out

Certificate filing and registered-office mechanics; the tax matters partner or partnership representative; books, records and meeting mechanics; regulatory tax-allocation provisions; representations and power-of-attorney clauses.

<!-- CLASSIFICATION:START -->
## Classification

Read by the application to route a source document to this file. Everything between these markers is stripped before any prompt is assembled: naming the phrasings that routed a document primes the model that reads them.

```json
{
  "signals": [
    {
      "id": "title-partnership-agreement",
      "category": "title",
      "tier": "decisive",
      "phrasings": [
        "Limited Partnership Agreement",
        "Amended and Restated Limited Partnership Agreement",
        "Amended and Restated Limited Partnership Agreement of"
      ]
    },
    {
      "id": "self-reference",
      "category": "self-reference",
      "tier": "decisive",
      "phrasings": [
        "this Partnership Agreement",
        "this Limited Partnership Agreement",
        "this Agreement of Limited Partnership"
      ]
    },
    {
      "id": "operative-partnership-parties",
      "category": "operative",
      "tier": "strong",
      "phrasings": [
        "General Partner",
        "Limited Partners",
        "a Nevada limited partnership",
        "Certificate of Limited Partnership",
        "Uniform Limited Partnership Act"
      ]
    },
    {
      "id": "operative-partnership-economics",
      "category": "operative",
      "tier": "strong",
      "phrasings": [
        "Participation Percentage",
        "Distributable Cash",
        "Tax Matters Partner",
        "Tax Distribution"
      ]
    },
    {
      "id": "transfer-substitute-partner",
      "category": "operative",
      "tier": "strong",
      "phrasings": [
        "Substitute Partner",
        "Substitute Limited Partner",
        "mere assignee",
        "Rights of Assignee"
      ]
    },
    {
      "id": "section-partnership-control",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Powers and Duties of the Partners",
        "solely responsible for the management of the Partnership",
        "Voting Rights of Limited Partners",
        "New General Partner"
      ]
    },
    {
      "id": "section-transfer-and-continuity",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Restrictions on Transfer",
        "Written Consent of General Partner Required",
        "Dissolution and Winding Up of the Partnership",
        "Continuation of Partnership"
      ]
    }
  ]
}
```
<!-- CLASSIFICATION:END -->
