# Eligibility and regional screening

Checked public rules on 2026-12-15. `Public criteria verified` means a first-party source described a route. `Applicant verified` requires matching private facts to the current program and product terms. The latter is pending for every route. A GitHub organization, a public repository and an OSS license establish public project facts only. See [Evidence](EVIDENCE.md) and [Opportunities](OPPORTUNITIES.md).

## Decision checklist

| Gate | Verify privately | Record in Git |
| --- | --- | --- |
| Applicant | Personal vs. organization account, authorized signer, real country of residence and access, headquarters/incorporation and beneficial ownership where required. | Route, verification date and pass/hold/ineligible label. |
| Beneficiary and use | Actual users/operators, deployment locations, data origin and transfer, model/provider path, workload ownership and eligible use. Review product, program and export rules together. | Approved public workload summary or reason category for hold. |
| Account | Good standing and account age, prior credits and usage, funded stage, sponsor/referral, signed authority, payment method and renewal behavior for the selected offer. | Requirement and evidence class, without invoices, keys, IDs or contact details. |
| Contribution and adoption | Verify maintainer role against public history. Use the specified rolling window, dependency source, deduplication and outside-contributor definition. | Sanitized dated receipts and exact public references. |
| Offer and approval | Verify current form, amount/unit, expiry/time zone and opt-in billing, covered and excluded SKUs, and limited data disclosure. Owner binds authorization to one package and destination. | Decision and package version. Keep offers and internal review records private. |

A private validation belongs to the actual applicant. Never substitute someone else's address, a proxy account, an intermediary API or a hosting location for an eligibility requirement. If terms do not resolve the actual combination, keep the path on hold. The owner can separately authorize a provider clarification.

## Provider location and spending constraints

| Product | Public rule and test for the actual applicant |
| --- | --- |
| OpenAI ChatGPT and API | Consult the [supported countries list](https://help.openai.com/en/articles/7947663-chatgpt-and-openai-api-supported-countries-and-territories). Iran was absent from the reviewed list. Hold any access from an unsupported location and review applicant/workload fit for each award. |
| Claude apps, API and authorized distribution | [Anthropic's supported regions policy](https://www.anthropic.com/legal/supported-regions) effective 2026-11-12 covers physical location, incorporation/HQ and majority ownership/control, including through cloud platforms and resellers. Iran was absent. Evaluate every applicable dimension. |
| Gemini API versus Google Cloud | Iran was absent from [Gemini API availability](https://ai.google.dev/gemini-api/docs/available-regions). Screen Google Cloud account and startup eligibility separately under the [program page](https://cloud.google.com/startup). A supported compute region does not establish eligibility to use Gemini. |
| GitHub Sponsors | [Payout regions and onboarding](https://docs.github.com/en/sponsors/getting-started-with-github-sponsors/about-github-sponsors) govern receipt of sponsorship funds. Iran was absent in the reviewed payout list. Read [GitHub trade controls](https://docs.github.com/en/site-policy/other-site-policies/github-and-trade-controls) separately for repo and product access. |
| Qoder | The [Pass rules](https://docs.qoder.com/events/opensource) require a supported region. [Qoder product terms](https://qoder.com/product-service?lang=en) include export restrictions. A complete current eligibility decision for the actual account is pending. |
| Kimi and DeepSeek | A global ambassador description and a pricing page are insufficient for location clearance. Check [Kimi program](https://www.kimi.ai/lp/kimi-ambassador) and account/API terms separately, and check [DeepSeek platform](https://platform.deepseek.com/) terms for the actual account and workload. Region and grant terms remain unverified for this applicant. |
| OpenRouter | Apply [OpenRouter terms](https://openrouter.ai/terms), the linked [startup terms](https://openrouter.ai/startups) and the model provider's terms. Confirm both routing jurisdiction and use permissions. Startup referral, prior spend, account country and expiry are separate gates. |
| Alibaba Cloud Model Studio | [Quota eligibility](https://www.alibabacloud.com/help/en/model-studio/new-free-quota) is Singapore / International for participating models. That is a service location and quota rule. Check actual billing, customer and deployment eligibility before activation. |
| AWS, Azure and Cloudflare | Verify supported account and billing country, end-use/export rules and permitted workloads against [AWS Activate](https://aws.amazon.com/activate/terms/), [Microsoft onboarding](https://learn.microsoft.com/en-us/startups/microsoft-for-startups/application) and [Cloudflare terms](https://www.cloudflare.com/terms/). Coverage depends on SKUs and remaining award balances. |
| Docker / Cloudflare OSS | The [Docker sponsorship terms](https://www.docker.com/community/open-source/-application/) and [Project Alexandria](https://www.cloudflare.com/lp/project-alexandria/) require genuinely noncommercial/nonprofit scope. Verify project operation and funding model; do not assume an OSS license demonstrates nonprofit operation. |
| CNCF / Sovereign Tech / DigitalOcean | [CNCF services](https://contribute.cncf.io/resources/services/cloud-infrastructure/) are for qualifying projects, [Sovereign Tech Fund](https://www.sovereign.tech/programs/fund) requires established dependency and contract authority, and [Hatch](https://try.digitalocean.com/hatch/) requires startup/account and partner verification. Validate geography, actual beneficiary, tax/billing or contracting terms, prior credits and usage separately. |
| Hugging Face, NVIDIA and NLnet | Check the [HF terms](https://huggingface.co/terms-of-service), [NVIDIA Inception criteria](https://www.nvidia.com/en-us/startups/) and [NLnet fund-specific eligibility](https://nlnet.nl/foundation/request/application.html). Public availability, interactive model access, GPU export and identifiable applicant eligibility are separate questions. |

The examples reflect product rules rather than a determination of anyone's residence, legal status or eligibility. Use only verifiable truthful facts. Record requirements without uploading private evidence to Git. When a regulatory determination is needed, use authorized professional review.

## Permitted workload boundary

Initial planning covers public OSS maintenance, local protocol fixtures, synthetic tests, disposable CI and, after measurement, a public demo or isolated model experiment. Production, customer information, credentials, private repositories and unrelated deployments require their own provider permission and owner authorization. Personal coding subscriptions remain with the named individual. Expired, ineligible or unverified allocations have a usable balance of zero in planning.

## Applied preflight

Qoder is an example of a public screening route because its official discretionary OSS route does not require the numerical thresholds for smaller active MCP/developer-tool projects. The owner clarified that no provider is selected and the current scope is provider-neutral preparation. This is a project-fit hypothesis, not a private eligibility verdict. See [the dated public activity receipt](EVIDENCE.md#requirement-specific-public-activity-receipt) and [first route field map](APPLICATIONS.md#first-route-work-packet).

| Requirement | Evidence state | Decision |
| --- | --- | --- |
| Public project and recent activity | Company repository and attributed recent commits/merged PRs checked at exact source; Apache-2.0 license read. | Public evidence available; no personal role or eligibility inferred. |
| Discretionary route | Official program accepts small active OSS/developer tools including MCP projects. | Reasonable candidate for review. No promised acceptance. |
| Numeric thresholds | Company has zero stars/forks in the dated baseline; broader eligible portfolio, dependents, package downloads and external counts not verified. | No numeric claim. |
| GitHub age/good standing/actual applicant role | Must be independently verified by the applicant. | Hold. |
| Personal account, actual geography, prior award and allowed usage | Must be confirmed privately before any form, including all applicable restrictions. | Hold. |
| Paid/free status and meter | Actual plan and credit forecast unverified. | Hold; no activation, spend or automatic award risk permitted without prior review. |

OpenAI's [current OSS form](https://openai.com/form/codex-for-oss/) requires a primary/core maintainer and reviews meaningful project usage or ecosystem importance; public development evidence does not establish that impact or applicant relationship. [Kimi's ambassador program](https://www.kimi.ai/lp/kimi-ambassador) rewards real community engagement and feedback; no program-specific community record, commitment, award term or access clearance has been verified here. Keep both on hold pending route-specific checks. No personal data, credentials or application answers are requested in public Git.

The coordinator can supply source references and a private checklist; only the applicant can attest to the applicant facts. A redacted pass/hold/ineligible decision requires private evidence and an explicit route selection. FUND-02-03 remains blocked until then.
