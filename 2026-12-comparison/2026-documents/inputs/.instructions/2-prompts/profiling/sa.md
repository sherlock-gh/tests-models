# Shareholders Agreement

## Profile Definition

A shareholders-agreement selection reference, read alongside the shared brief. These expectations apply where the agreement addresses them; they are not a checklist of clauses every agreement must contain.

### Summary properties

- **Corporation:** the company or companies the agreement covers.
- **Dated:** the agreement's date.
- **Shareholders:** each holder, under the document's own term, with the shares or percentage the document states.
- **Governing Law:** the state.

### What advisors look for

- **Companies and shareholders.** Each company the agreement covers, its date and each amendment with what it changed; each shareholder's shares and the classes of stock.
- **Transfer restrictions.** What a shareholder may not do with shares; permitted transfers to family members and trusts; eligibility conditions for family owners; the consents required.
- **Buy-sell.** Each triggering event — a proposed sale, death, disability, bankruptcy, divorce, termination of employment, failure of an eligibility condition — and who must offer or may buy, in what order and within what period.
- **Price and payment.** How value is set and by whom, and any discounts; down payment, note terms and security; the use of life insurance proceeds.
- **Governance.** Board and voting arrangements, decisions that need a supermajority or unanimous consent, deadlock resolution, preemptive rights, and when the agreement terminates.

### What can stay out

Closing and notice mechanics; share-certificate legends; representations.

<!-- CLASSIFICATION:START -->
## Classification

Read by the application to route a source document to this file. Everything between these markers is stripped before any prompt is assembled: naming the phrasings that routed a document primes the model that reads them.

```json
{
  "signals": [
    {
      "id": "title-shareholders-agreement",
      "category": "title",
      "tier": "decisive",
      "phrasings": [
        "Shareholders Agreement",
        "Shareholders' Agreement",
        "Stockholders Agreement",
        "Stockholders' Agreement",
        "Shareholder Agreement"
      ]
    },
    {
      "id": "self-reference",
      "category": "self-reference",
      "tier": "decisive",
      "phrasings": [
        "this Shareholders Agreement",
        "this Shareholders' Agreement",
        "this Stockholders Agreement",
        "this Stockholders' Agreement",
        "this Shareholder Agreement"
      ]
    },
    {
      "id": "operative-corporate-parties",
      "category": "operative",
      "tier": "supporting",
      "phrasings": [
        "the Corporation",
        "owners of all the issued and outstanding shares",
        "issued and outstanding shares of capital stock",
        "shares of capital stock of the Corporation",
        "restrict the transfer, encumbrance or other disposition"
      ]
    },
    {
      "id": "role-shareholder-board",
      "category": "role_nouns",
      "tier": "supporting",
      "phrasings": [
        "Shareholder",
        "Shareholders",
        "Board of Directors",
        "Certificate of Incorporation",
        "Business Corporation Law"
      ]
    },
    {
      "id": "share-transfer-and-buyout",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "capital stock",
        "stock certificate",
        "Voting Shares",
        "Non-Voting Shares",
        "purchase price per Share",
        "Prohibited Transfer"
      ]
    },
    {
      "id": "corporate-tax-and-status",
      "category": "section_signatures",
      "tier": "supporting",
      "phrasings": [
        "Subchapter",
        "S\" corporation",
        "S Status",
        "redeem Shares"
      ]
    }
  ]
}
```
<!-- CLASSIFICATION:END -->
