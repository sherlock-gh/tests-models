# Operating Agreement

## Profile Definition

An operating-agreement selection reference, read alongside the shared brief. These expectations apply where the agreement addresses them; they are not a checklist of clauses every agreement must contain.

### Summary properties

- **Company:** the company's name.
- **State:** the state it is formed under.
- **Formed:** the formation date, where stated.
- **Dated:** the agreement's date, and the dates of the agreement it restates and of each amendment it contains.
- **Members:** each member, with the percentage the document states.
- **Manager:** the named manager or managers.

### What advisors look for

- **Company and members.** The company and its purpose, its formation and agreement dates, and each amendment or restatement with what it changed; each member's interest or units and any classes; the company's tax classification.
- **Control.** Managers, how they are appointed, removed and replaced; what members vote on and the thresholds; limits on the managers' authority.
- **Economics.** Capital contributions and calls; how profits, losses and distributions are shared, including preferred returns, orders of priority and tax distributions; manager compensation.
- **Transfer and exit.** Restrictions on transfer, permitted transfers to family members and trusts, and when an assignee becomes a member; purchase options, rights of first refusal and put or call rights, with their triggering events, price and payment terms.
- **Term and dissolution.** Duration, dissolution events and how assets are distributed on liquidation.

### What can stay out

Books, records, bank accounts and fiscal year; meeting and notice mechanics; regulatory tax-allocation provisions such as qualified income offsets and minimum-gain chargebacks; representations, power-of-attorney and dispute-procedure clauses.

<!-- CLASSIFICATION:START -->
## Classification

Read by the application to route a source document to this file. Everything between these markers is stripped before any prompt is assembled: naming the phrasings that routed a document primes the model that reads them.

```json
{
  "signals": [
    {
      "id": "title-operating-agreement",
      "category": "title",
      "tier": "decisive",
      "phrasings": [
        "Operating Agreement",
        "Limited Liability Company Operating Agreement",
        "Limited Liability Company Agreement",
        "Company Agreement",
        "Amended and Restated Operating Agreement",
        "Amended and Restated Limited Liability Company Agreement",
        "Second Amended and Restated Limited Liability Company Agreement"
      ]
    },
    {
      "id": "self-reference",
      "category": "self-reference",
      "tier": "decisive",
      "phrasings": [
        "this Operating Agreement",
        "this Limited Liability Company Agreement",
        "this Limited Liability Company Operating Agreement",
        "this Company Agreement"
      ]
    },
    {
      "id": "operative-llc-governance",
      "category": "operative",
      "tier": "strong",
      "phrasings": [
        "the business and affairs of the Company",
        "governing the affairs of the limited liability company",
        "by and among the Members",
        "the Members of the Company hereby agree",
        "this Agreement is entered into by and among"
      ]
    },
    {
      "id": "entity-llc-formation",
      "category": "operative",
      "tier": "supporting",
      "phrasings": [
        "limited liability company",
        "Articles of Organization",
        "Certificate of Formation",
        "Limited Liability Company Act",
        "organized under the laws of",
        "formed under the laws of"
      ]
    },
    {
      "id": "role-member-manager",
      "category": "role_nouns",
      "tier": "strong",
      "phrasings": [
        "Managing Member",
        "membership interest",
        "the Members",
        "the Manager",
        "Manager-Managed",
        "Member-Managed"
      ]
    },
    {
      "id": "section-capital-contributions",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Capital Contributions",
        "Capital Accounts",
        "Initial Capital Contribution",
        "Additional Capital Contributions"
      ]
    },
    {
      "id": "section-distributions-allocations",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Distributions",
        "Allocations",
        "Tax Distributions",
        "Distributable Cash",
        "allocated among the Members"
      ]
    },
    {
      "id": "section-management",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Management of the Company",
        "Authority of the Manager",
        "Appointment of Manager",
        "Powers of the Manager",
        "Removal of the Manager"
      ]
    },
    {
      "id": "section-transfer-restrictions",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Transfer of Membership Interest",
        "Restrictions on Transfer",
        "Permitted Transfers",
        "Permitted Transferee",
        "Right of First Refusal"
      ]
    },
    {
      "id": "tax-classification-posture",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "treated as a partnership for federal income tax purposes",
        "disregarded entity",
        "Partnership Representative",
        "single-member limited liability company"
      ]
    },
    {
      "id": "ownership-units-percentage",
      "category": "role_nouns",
      "tier": "supporting",
      "phrasings": [
        "Percentage Interest",
        "Membership Units",
        "Sharing Ratio",
        "Ownership Interest"
      ]
    }
  ]
}
```
<!-- CLASSIFICATION:END -->
