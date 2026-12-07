# Serverless Microservices for E-Governance

A classroom proof of concept for modernising a traffic-fine application on Azure. A clerk looks up a fictional fine and records that a case was viewed. Each operation has its own HTTP endpoint, JavaScript code and independently deployable Azure Function App.

**Deploy in the browser.** Start with the [click-by-click Azure and GitHub guide](docs/deploy.md). One template creates the resources and installs both functions. Then import the functions into the gateway using two portal forms. No terminal, package installation, or GitHub connection is required.

## Architecture

The assumed legacy application runs its fine-schedule and logging modules in one process on an always-on VM. Updating either module requires deploying the whole application. This PoC extracts two capabilities behind a common gateway. A migration team could route lookup traffic first, compare responses against the existing schedule, then move event writes after checking row counts and duplicate handling. Existing payments and appeals would stay on their original routes.

```mermaid
flowchart LR
    C["Clerk using portal test console"] -->|"HTTPS + subscription key"| G["Azure API Management · Consumption"]
    G -->|"GET /fines/lookup"| F["Fine lookup · Function App"]
    G -->|"POST /cases/events"| L["Case log · Function App"]
    F --> R["In-code demo fine schedule"]
    L -->|"Insert case + event ID"| T[("Azure Table Storage · CaseEvents")]
```

The client makes two calls. Looking up a fine returns an amount. Logging an event is a separate, explicit action. The gateway checks the client's subscription key and forwards a backend function key. These keys identify an API consumer and authorize backend calls. An actual citizen-facing service would also need user identity, role checks and a retention policy.

| Deliverable | Where to find it |
|---|---|
| Fine lookup | [Complete JavaScript](services/fine-lookup/index.js) |
| Case event logging | [Complete JavaScript](services/case-log/index.js) |
| Infrastructure and HTTP trigger definitions | [Azure portal deployment template](infra/azuredeploy.json) |
| Cost-benefit analysis | [Workload, assumptions, totals and payback](docs/tco.md) |
| Live demonstration | [Portal tests and submission instructions](docs/deploy.md) |
| Screenshots from your deployment | [Evidence folder](evidence/) |

## How to explain it in one minute

“In the old design, changing a fine amount meant redeploying the same application that wrote case history. Here the gateway gives the clerk one address, but sends each request to the app responsible for it. I can change the rate in the lookup app without redeploying the logger. A parking lookup returns 200 demo rupees. When I record the event, the logger stores a row under the case ID. If I press Send twice with the same event ID, the table still has one row. Consumption billing suits this example because the demonstration has long idle periods. The cost analysis shows how the answer changes when migration work is included.”

Both apps share a Consumption hosting plan and one storage account to keep the exercise small. Each uses its own content share. The case log owns the business table. A production design should narrow storage permissions with managed identities and separate storage accounts if isolation is required. The schedule is illustrative and the sample uses synthetic case IDs.

## Editing the source later

The template embeds the two JavaScript files so deployment works from a browser. After changing a source file in a local checkout, rebuild the template with `python3 infra/build.py` and redeploy it to the same resource group. The supplied template is already built.
