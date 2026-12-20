# Topic maps

Starting outlines per technology. Pick the sections that fit the role and level, then add job-specific scenarios. Each map ends with "check before writing": facts that change often, which you should verify or phrase carefully.

## Contents
- [Angular](#angular)
- [React](#react)
- [C# and .NET](#c-and-net)
- [Azure](#azure)
- [AWS](#aws)
- [Building with LLMs](#building-with-llms)
- [Other topics](#other-topics)

---

## Angular

**Primer ideas:** why a complete framework (router, forms, HTTP, DI, CLI), TypeScript first, predictable 6-month releases with 18-month support; where signals fit vs RxJS; what changed since the reader's last version.

| Section | Topics |
|---|---|
| Fundamentals | lifecycle hooks, constructor vs `ngOnInit`, component communication (`input`, `output`, `model`), directives vs pipes vs services, content projection, pure pipes, view encapsulation |
| Architecture | standalone vs NgModules, DI hierarchy and `inject()`, routing (lazy loading, functional guards, resolvers, `canMatch`), `angular.json`, control flow and `@defer`, SSR and hydration |
| RxJS | Observable vs Promise, subjects, hot vs cold, `shareReplay`, flattening operators, combination operators, error handling, memory leaks |
| Signals and change detection | `signal`/`computed`/`effect`/`linkedSignal`/`resource`, signal inputs and queries, RxJS interop, diamond problem, Zone.js, OnPush, zoneless |
| Forms | reactive vs template-driven, typed forms, custom and async validators, cross-field validation, `ControlValueAccessor`, Signal Forms (experimental) |
| Quality | testing (TestBed, harnesses, `HttpTestingController`), interceptors and `ErrorHandler`, security (sanitization, XSRF), i18n, accessibility (CDK a11y) |
| Upgrades | version-by-version changes, `ng update` process, migration schematics, Material MDC migration |

**Code review snippets:** nested subscribe, OnPush + mutation, leaking `interval`, `catchError` outside `switchMap`, `effect` instead of `computed`, date sent with `toISOString()`.

**Check before writing:** which version made something stable or default (signals APIs, zoneless, Vitest as default runner, Signal Forms status), deprecations of `*ngIf`/`*ngFor`.

---

## React

**Primer ideas:** library, not framework (you choose router, data fetching, state); component model and one-way data flow; the rendering model (render → commit, re-render on state change); where hooks fit; server vs client components; frameworks (Next.js, React Router framework mode, Vite SPA).

| Section | Topics |
|---|---|
| Fundamentals | JSX, props vs state, keys in lists, controlled vs uncontrolled inputs, composition vs inheritance, lifting state up, context |
| Hooks | `useState` (functional updates), `useEffect` (dependencies, cleanup, when you don't need an effect), `useRef`, `useMemo`/`useCallback`, custom hooks, rules of hooks, stale closures, `useReducer` |
| Rendering and performance | what triggers a re-render, `React.memo`, referential equality, React Compiler (automatic memoization), virtualization of long lists, code splitting with `lazy`/`Suspense`, profiling with React DevTools |
| Modern React | concurrent rendering, `useTransition`/`useDeferredValue`, Suspense for data, Server Components vs Client Components, Server Actions, `use()`, `useActionState`, `useOptimistic` |
| Data and state | server state vs client state, TanStack Query or RTK Query (caching, invalidation), Redux Toolkit vs Zustand vs context, forms (React Hook Form + schema validation with Zod) |
| TypeScript with React | typing props and events, generic components, discriminated unions for UI state |
| Quality | React Testing Library (test behavior, not implementation), mocking fetch with MSW, error boundaries, accessibility, XSS and `dangerouslySetInnerHTML` |

**Code review snippets:** stale closure in `setInterval`, missing effect cleanup, derived state copied into `useState` + `useEffect`, object literal in a dependency array causing loops, index as `key` in a sortable list, fetching in an effect without handling race conditions.

**Check before writing:** what React 19 made stable, React Compiler status, which APIs are framework-only (Server Components, Server Actions), Create React App being deprecated.

---

## C# and .NET

**Primer ideas:** one platform for web APIs, background services, desktop and cloud; yearly releases with LTS (even) and STS (odd) versions; performance; strong typing and modern language features; ASP.NET Core as the web stack.

| Section | Topics |
|---|---|
| C# fundamentals | value vs reference types, `struct` vs `class` vs `record`, nullable reference types, `==` vs `Equals`, boxing, immutability, pattern matching, `init`/`required` members, primary constructors |
| Collections and LINQ | `IEnumerable` vs `IQueryable` vs `List`, deferred execution, multiple enumeration, `Select` vs `SelectMany`, `First` vs `Single`, performance traps |
| Async | `async`/`await` mechanics, `Task` vs `ValueTask`, deadlocks with `.Result`/`.Wait()`, `ConfigureAwait`, `CancellationToken`, `Task.WhenAll`, async streams (`IAsyncEnumerable`), `async void` |
| Memory and performance | GC generations, `IDisposable` and `using`, `Span<T>`/`Memory<T>`, allocations, `StringBuilder`, benchmarking with BenchmarkDotNet |
| ASP.NET Core | middleware pipeline and order, DI lifetimes (singleton/scoped/transient, captive dependencies), minimal APIs vs controllers, configuration and options pattern, model validation, filters, authentication and authorization (JWT, policies), `ProblemDetails`, rate limiting, health checks |
| Data access | EF Core (tracking vs no-tracking, N+1, `Include`, migrations, concurrency tokens), Dapper for hot paths, transactions, connection pooling |
| Architecture | clean/onion architecture, CQRS and MediatR (and when it's overkill), background work (`BackgroundService`, queues), messaging (Service Bus, RabbitMQ), resilience with Polly / `Microsoft.Extensions.Http.Resilience` |
| Quality | xUnit/NUnit, Moq or NSubstitute, `WebApplicationFactory` integration tests, Testcontainers, logging with `ILogger` and structured logs, OpenTelemetry |

**Code review snippets:** `.Result` on an async call in a request, `async void` event handler, scoped service injected into a singleton, `IQueryable` enumerated twice, `new HttpClient()` per request (use `IHttpClientFactory`), missing `CancellationToken`, EF N+1 in a loop.

**Check before writing:** current LTS and latest .NET and C# versions, which language features belong to which C# version, EF Core version specifics.

---

## Azure

**Primer ideas:** the resource hierarchy (tenant → management groups → subscriptions → resource groups → resources), identity at the center (Entra ID, formerly Azure AD), the shared responsibility model, choosing compute by level of control, infrastructure as code.

| Section | Topics |
|---|---|
| Fundamentals | regions and availability zones, resource groups, ARM, tags, pricing basics, SLAs |
| Identity and security | Entra ID, app registrations vs service principals vs managed identities (system vs user assigned), RBAC (scope, built-in roles, least privilege), Key Vault (secrets, keys, certificates, references from App Service), Conditional Access, Defender for Cloud |
| Compute | App Service (plans, deployment slots, scaling), Functions (triggers, bindings, hosting plans, cold start, Durable Functions), Container Apps vs AKS vs Container Instances, VMs and scale sets |
| Storage and data | Blob (tiers, lifecycle, SAS tokens vs managed identity), Queue/Table/Files, Azure SQL (DTU vs vCore, elastic pools), Cosmos DB (partition keys, RU/s, consistency levels), Redis cache |
| Integration | Service Bus (queues vs topics, sessions, dead-letter) vs Storage Queues vs Event Grid vs Event Hubs, API Management, Logic Apps |
| Networking | VNets and subnets, NSGs, private endpoints vs service endpoints, Application Gateway / Front Door / Load Balancer / Traffic Manager |
| DevOps and IaC | Bicep vs ARM vs Terraform, Azure DevOps and GitHub Actions pipelines, environments and approvals, workload identity federation for pipelines |
| Observability and reliability | Azure Monitor, Application Insights (distributed tracing), Log Analytics and KQL, alerts, backup and disaster recovery, the Well-Architected Framework |

**Scenario questions work well:** "An App Service needs to read a secret without storing credentials. How?", "Choose between Service Bus and Event Grid for order processing", "Your Function times out under load. What do you check?"

**Check before writing:** current service names (Entra ID, Container Apps features), Functions hosting plan names (Flex Consumption), anything about pricing or limits.

---

## AWS

**Primer ideas:** global infrastructure (regions, AZs, edge), IAM as the foundation, the shared responsibility model, choosing between managed and self-managed, the Well-Architected Framework pillars.

| Section | Topics |
|---|---|
| Fundamentals | regions and AZs, accounts and AWS Organizations, pricing models (on-demand, reserved, savings plans, spot), service quotas |
| IAM and security | users vs roles vs policies, identity vs resource policies, least privilege, assuming roles, IAM Identity Center, KMS, Secrets Manager vs Parameter Store, security groups vs NACLs |
| Compute | EC2 (instance types, Auto Scaling groups), Lambda (triggers, cold starts, concurrency, limits), ECS vs EKS vs Fargate, Elastic Beanstalk |
| Storage and databases | S3 (storage classes, lifecycle, presigned URLs, versioning, bucket policies), EBS vs EFS, RDS vs Aurora, DynamoDB (partition and sort keys, GSIs, capacity modes), ElastiCache |
| Integration | SQS (standard vs FIFO, visibility timeout, DLQ) vs SNS vs EventBridge vs Kinesis, Step Functions, API Gateway (REST vs HTTP API) |
| Networking | VPC, public vs private subnets, NAT gateway, route tables, VPC endpoints, ALB vs NLB, CloudFront, Route 53 routing policies |
| DevOps and IaC | CloudFormation vs CDK vs Terraform, CodePipeline/CodeBuild or GitHub Actions with OIDC roles, blue/green and canary deployments |
| Observability and reliability | CloudWatch (metrics, logs, alarms), X-Ray, CloudTrail, backups, multi-AZ vs multi-region, RTO and RPO |

**Scenario questions work well:** "Let users upload large files directly to S3 securely", "A Lambda behind API Gateway is slow on the first call. Why and what do you do?", "Design a queue-based order pipeline that never loses messages".

**Check before writing:** service availability changes (some services closed to new customers), Lambda limits and runtimes, pricing.

---

## Building with LLMs

For Claude, OpenAI and similar APIs, coding agents (Claude Code, Codex), and AI architecture certifications. `assets/example-study-sheet.json` covers the core of this map.

**Primer ideas:** one call vs workflow vs agent; what a token, a context window and a tool are; enforce in code what must always hold; which product does what (chat app, API, coding agent).

| Section | Topics |
|---|---|
| Models and the API | choosing a model, reasoning effort, stop reasons, streaming, state between calls, model retirement |
| Agents and workflows | the loop and its limits, routing, chaining, parallel calls, evaluator loops, subagent briefs, when not to use an agent |
| Tools and MCP | descriptions and schemas, strict mode, error categories, partial failures, MCP tools vs resources vs prompts, remote vs local servers |
| Prompts and structured output | explicit criteria, varied examples, schemas and nullable fields, checks in code, retry with feedback |
| Context and cost | prompt caching order, summarising and clearing, facts that must survive, token counting, batches |
| Safety and review | limits in handlers, identity from the system, prompt injection, escalation triggers, accuracy by segment, source tracking |
| Coding agents | project instructions, scoped rules, skills, hooks, permissions and sandbox, plan first, running in CI |

**Scenario questions work well:** "The agent sometimes breaks a limit that is in its prompt", "Caching is on but nothing is read from the cache", "The nightly job hits rate limits", "Review in the same session misses the bugs".

**Find-the-bug snippets:** retry with the same request, swallowed subagent failure, batch results matched by position, timestamp at the start of the prompt, tool results sent back without the assistant turn.

**Check before writing:** model names, prices, defaults, limits, beta features and parameter names change every few months. Verify each in the provider's documentation and write the month you checked in the intro.

---

## Other topics

For a technology not listed (Vue, Node.js, Python, Kubernetes, SQL, system design, and so on), build the map the same way:

1. Primer: why people choose it, honest trade-offs, what changed recently.
2. Fundamentals someone uses daily.
3. The 3–5 areas where real projects go wrong (concurrency, state, performance, security, data).
4. Tooling, testing and operations.
5. Scenarios from the job description.
6. Buggy snippets that show the classic mistakes.
