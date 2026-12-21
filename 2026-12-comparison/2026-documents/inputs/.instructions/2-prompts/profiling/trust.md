# Trust

## Profile Definition

A trust-specific selection reference, read alongside the shared brief. These expectations apply where the trust addresses them; they are not a checklist of clauses every trust must contain.

### Summary properties

- **Trust:** the name the document gives the trust, or each trust it creates.
- **Dated:** the agreement's date, and each amendment or restatement date the document states.
- **Settlor:** the name or names, under the document's own term (Settlor, Grantor, Trustor).
- **Trustee:** the initial trustee or trustees.
- **Successor Trustees:** the names appointed to follow, in the order the document names them.
- **Trust Protector:** the name, under the document's own term (Trust Protector, Trust Advisor, Special Advisor), where one is named.

### What advisors look for

- **Arrangement and property.** Settlor, date and operative amendments; whether the trust is revocable; each distinct trust or share, its purpose, funding and property character.
- **Control and succession.** Trustees, Co-Trustees and protectors, with replacement order and removal rights; the Trust Protector's powers; who may amend, revoke or terminate; when a beneficiary becomes trustee.
- **Benefits over time.** Income and principal beneficiaries at each stage; distribution standards, principal withdrawal ages and powers of appointment; amounts or shares, conditions, termination and alternate recipients.
- **Protections.** Survival conditions, and powers to withhold or postpone distributions.
- **Business and tax.** Business interests, qualified-heir terms, binding ownership agreements, S corporation provisions and retirement accounts; funding formulas, GST divisions and grantor-trust status.

### What can stay out

Routine acceptance, notice-delivery and execution mechanics; exhaustive investment, insurance-option or supplemental-needs expense lists; repeated statutory wording and tax arithmetic that adds no distinct allocation consequence.

<!-- CLASSIFICATION:START -->
## Classification

Read by the application to route a source document to this file. Everything between these markers is stripped before any prompt is assembled: naming the phrasings that routed a document primes the model that reads them.

```json
{
  "identity": {
    "file_name": ["Irrevocable Trust", "Revocable Trust"],
    "text": ["this Trust"]
  },
  "signals": [
    {
      "id": "title-trust-agreement",
      "category": "title",
      "tier": "decisive",
      "phrasings": [
        "Trust Agreement",
        "Revocable Trust Agreement",
        "Irrevocable Trust Agreement",
        "Amended and Restated Trust Agreement",
        "Trust Indenture",
        "Act of Donation in Trust",
        "Revocable Community Property Trust"
      ]
    },
    {
      "id": "title-declaration-or-certification-of-trust",
      "category": "title",
      "tier": "decisive",
      "phrasings": ["Declaration of Trust", "Certification of Trust"]
    },
    {
      "id": "self-reference",
      "category": "self-reference",
      "tier": "decisive",
      "phrasings": [
        "this Trust Agreement",
        "this Declaration of Trust",
        "this Trust Indenture"
      ]
    },
    {
      "id": "settlor-grantor-trustor-declaration",
      "category": "settlor declaration",
      "tier": "strong",
      "phrasings": ["Grantor", "Trustor", "Trustors", "Settlor", "Trustmaker"]
    },
    {
      "id": "reserved-amendment-revocation-power",
      "category": "revocation",
      "tier": "strong",
      "phrasings": [
        "alter, amend or revoke this trust",
        "amend or revoke this trust",
        "revoke this trust",
        "revoke, or terminate this Trust Agreement",
        "revoke or terminate the Trust",
        "reserves the right, at any time and from time to time, to revoke",
        "Amendment, Revocation"
      ]
    },
    {
      "id": "trustee-appointment-and-succession",
      "category": "fiduciary appointment",
      "tier": "strong",
      "phrasings": [
        "Successor Trustee",
        "currently acting trustee",
        "acting Trustee of the trust",
        "the Trustee hereby accepts"
      ]
    },
    {
      "id": "trust-administration-terms",
      "category": "trust administration",
      "tier": "supporting",
      "phrasings": [
        "Trust Estate",
        "Trust Protector",
        "held in trust",
        "in trust for the benefit of"
      ]
    }
  ]
}
```
<!-- CLASSIFICATION:END -->
