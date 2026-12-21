# Supplemental Executive Retirement Plan

## Profile Definition

A SERP selection reference, read alongside the shared brief. These expectations apply where the plan or agreement addresses them; they are not a checklist of clauses every plan must contain.

### Summary properties

- **Company:** the employer.
- **Employee:** the participant, under the document's own term.
- **Position:** the participant's title.
- **Effective Date:** the date the agreement takes effect.

### What advisors look for

- **Plan and participant.** The employer, the participant and their role, the effective date and each amendment; the stated purpose.
- **How the benefit accrues.** The contribution or accrual formula and the profitability or performance conditions it depends on; how balances earn interest or investment returns; any insurance or other funding vehicle.
- **Vesting and forfeiture.** Each vesting event — service, age, retirement, disability, death, termination without cause, change of control, plan termination, becoming an owner — and each forfeiture event, including breach of a covenant.
- **Payment.** When and in what form the benefit is paid on each event; the beneficiary on death; any bar on acceleration.
- **Covenants and security.** Non-competition, non-solicitation and confidentiality covenants, with their duration and scope and the consequence of breach; that the benefit is unfunded and subject to the employer's creditors; the plan's stated status under Section 409A and ERISA.

### What can stay out

Claims procedures, plan-administration mechanics, statements that the plan is not a contract of employment, and worked examples of the formula.

<!-- CLASSIFICATION:START -->
## Classification

Read by the application to route a source document to this file. Everything between these markers is stripped before any prompt is assembled: naming the phrasings that routed a document primes the model that reads them.

```json
{
  "signals": [
    {
      // Known gap: the bare "Deferred Compensation Agreement" is absent from the title, so a
      // plainly titled SERP whose employer is an LLC ties with oa (incidental member/manager
      // language) and goes to human review. Observed on one of 30 corpus documents.
      "id": "title-serp",
      "category": "title",
      "tier": "decisive",
      "phrasings": [
        "Supplemental Executive Retirement Plan",
        "Supplemental Executive Retirement Agreement",
        "Salary Continuation Agreement",
        "Salary Continuation Plan",
        "Executive Salary Continuation",
        "Supplemental Retirement Benefit Agreement",
        "Nonqualified Deferred Compensation Agreement",
        "Non-Qualified Deferred Compensation Agreement"
      ]
    },
    {
      "id": "self-reference",
      "category": "self-reference",
      "tier": "decisive",
      "phrasings": [
        "this Supplemental Executive Retirement Plan",
        "this Supplemental Executive Retirement Agreement",
        "this Salary Continuation Agreement",
        "this Salary Continuation Plan",
        "this Supplemental Retirement Benefit Agreement",
        "this Nonqualified Deferred Compensation Agreement",
        "this Non-Qualified Deferred Compensation Agreement",
        "this Deferred Compensation Agreement",
        "this SERP"
      ]
    },
    {
      "id": "operative-serp-benefit",
      "category": "operative",
      "tier": "supporting",
      "phrasings": [
        "SERP",
        "SERP Benefits",
        "salary continuation benefits",
        "supplemental retirement benefit",
        "nonqualified deferred compensation",
        "accrue on the books of the Company"
      ]
    },
    {
      "id": "tax-posture-409a",
      "category": "operative",
      "tier": "supporting",
      "phrasings": [
        "Section 409A",
        "Code Section 409A",
        "IRC Section 409A",
        "nonqualified plan",
        "non-qualified plan"
      ]
    },
    {
      "id": "vesting-and-payment-mechanics",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "separation from service",
        "involuntary termination without cause",
        "years of participation",
        "monthly installments",
        "monthly payments",
        "Survivor Benefit",
        "vested benefits"
      ]
    },
    {
      "id": "benefit-formula-metrics",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "NPBIT",
        "net profit before income taxes",
        "credited interest",
        "deferred account"
      ]
    }
  ]
}
```
<!-- CLASSIFICATION:END -->
