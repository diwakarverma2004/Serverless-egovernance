# Cost-benefit analysis

**Under the assumptions below, keeping the VM costs $276 over the first year and migrating costs $196. The estimated first-year saving is $80 (29%).** This is a planning scenario in USD. Replace the assumed rates with your subscription's regional estimates before using it for a budget.

## Workload and scope

Compare one small traffic office running the same two operations in one region. Assume 10,000 lookups and 10,000 event submissions a month, one gateway operation and one function invocation per request. Each invocation averages 0.25 seconds at 0.25 GB. That uses 1,250 GB-seconds per month. Assume 1 GB of retained event data, small responses and no paid monitoring add-on. Both designs store the same business records. The VM is a single-instance Linux baseline, with the application serving HTTPS directly. Its original development cost is sunk.

| Monthly input (USD) | Existing monolith | Azure serverless |
|---|---:|---:|
| Application compute | $14.60 (730 h × assumed $0.020/h) | $0 under available Consumption grants |
| VM OS disk | $2.40 assumed | $0 |
| Gateway | Included in app | $0 under available APIM Consumption grant |
| Storage capacity and transactions, including function host storage on Azure | $1 allowance | $1 allowance |
| Maintenance at $20/h | $5 (15 minutes) | $2 (6 minutes) |
| **Recurring total per month** | **$23** | **$3** |

The Windows Functions Consumption plan publishes a monthly grant of 1 million requests and 400,000 GB-seconds for eligible subscriptions. API Management Consumption includes the first 1 million monthly operations per subscription. This example assumes sufficient unused grants. Table operations, capacity and Function App backing storage can still accrue charges. The $1 lines are illustrative allowances. [Functions pricing](https://azure.microsoft.com/en-us/pricing/details/functions/) · [Gateway pricing](https://azure.microsoft.com/en-us/pricing/details/api-management/) · [Table pricing](https://azure.microsoft.com/en-us/pricing/details/storage/tables/)

## Ownership and payback

- One-time migration engineering allowance: 8 hours × $20 = $160. This represents analysis, conversion and verification beyond the classroom deployment. Keeping the working monolith has no new migration expense.
- Year one: monolith = 12 × $23 = $276. Serverless = $160 + 12 × $3 = $196. Saving = $80, or 29.0%.
- Break-even: $160 ÷ ($23 − $3) = 8 months. At 3 months, the monolith costs $69 and serverless costs $169. The migration pays back only if the service runs long enough.
- Sensitivity: if migration takes 16 hours, first-year serverless TCO becomes $356 and break-even moves to month 16. Higher traffic, exhausted grants, premium gateway requirements and paid telemetry can change the result.
- Operational benefit: the lookup can be released alone, and the office avoids patching a guest OS. Trade-offs include occasional cold-start latency and diagnosing requests that cross a gateway, app and storage service.

For a regional estimate, open the calculator, choose the same region for both designs, and add Virtual Machines, Managed Disks, Functions, API Management and Storage Accounts. Select the Consumption tiers, Standard LRS storage and your subscription offer. Substitute the resulting figures in the table. Taxes, redundancy across regions, backups and production identity integration are outside this classroom comparison. [Azure Pricing Calculator](https://azure.microsoft.com/en-us/pricing/calculator/)
