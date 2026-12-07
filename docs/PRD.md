Engineering Change Copilot — PRD (reference version)
Dec 5, 2026 · @Akash
An assistant for engineers handling customer change requests on flexible shafts and medical components. It catches missing information at intake, finds the correct part drawing at its latest revision, and gives every reviewer a one-page summary, aiming to cut the engineering change cycle from about a week to about 3 days. Every output is reviewed by an engineer; nothing goes to a customer automatically.
1. Problem
An engineering change (ECR/ECN) takes about a week, and part of that time is spent on work a machine could prepare.
Today's process
• New customers: sales captures the requirements and opens a contract review (CR) in the internal dashboard. The CR is routed to planning, engineering and quality, who each decide whether the company can make the part.
• Existing customers: the customer emails engineering directly with a change, for example a different shaft length or material. An engineer raises an ECR, opens the previous SolidWorks drawing for that customer's part, revises it, and the change goes through approval as an ECN.
• Reference material lives in the document management system: drawings, specifications and data sheets.
Why an ECN takes about a week
Cause
What happens
(a) Queues
The ECN waits in each department until someone is free
(b) Bounce-backs
A reviewer finds missing information, the customer is asked, and review restarts
(c) Repeated research
Engineering, quality and planning each look up the same part history separately
A correctness risk: finding a drawing takes 2 to 3 minutes, but engineers sometimes open an older revision. For aerospace and medical parts, building to the wrong revision is costly and potentially unsafe.
Business impact: slow replies lose deals and tie up engineers who should be working on other projects.
2. Users
User
Role
What they need most
Primary: engineer
Handles ECRs and ECNs, revises drawings
Accuracy, the right part at the right revision, with the source shown
Reviewers: quality, planning
Approve or reject the change
A short summary so they don't repeat research
Sales
Receives customer requests
Fast clarification questions when information is missing
Management
Owns delivery and customer relationships
Shorter cycle time, fewer errors
Accuracy comes before speed and convenience: these parts go into aircraft and medical equipment.
3. Goals and non-goals
Goals
1.  Find the correct customer part and its latest drawing revision, with related documents.
2.  Catch missing information when a request arrives, before review starts.
3.  Give every reviewer a one-page summary of the change.
Non-goals for v1
• No automatic replies to customers: every output is reviewed by an engineer first.
• No pricing.
• No changes to routing or approval queues. Queue delays (cause a) are a process problem, not an AI problem.
• No editing of CAD files. The copilot reads drawing PDFs and metadata; engineers still revise drawings in SolidWorks.
4. Key scenario
Customer email (made up):
Hi, for part FS-200 we need the shaft 50 mm longer and in stainless instead of carbon steel. Please confirm feasibility.
The torque requirement at the new length is missing.
What the copilot does
1.  Extracts the change into fields: customer, part number FS-200, change type (length +50 mm, material carbon steel to stainless).
2.  Checks for missing information against what an ECR needs, and flags that torque at the new length is not given.
3.  Drafts a clarification question for the customer, for example: "Please confirm the required torque at the new length." The engineer edits and sends it.
4.  Finds the drawing: part FS-200 at its latest revision, plus related specifications and material data sheets, each with a link and revision number.
5.  Writes a review summary: what changes, which drawings and documents are affected, and material notes for quality and planning.
6.  The engineer reviews everything before anything goes to the customer or into the ECR.
When information is missing: the copilot never guesses a value. It lists what is missing and drafts the question; where a past drawing gives a reasonable default, it shows that value as a suggestion, clearly labelled, for the customer to confirm.
5. Features
Feature
Release
Solves
Intake check: extract the change into fields, flag missing information, draft customer questions
MVP
Bounce-backs (cause b)
Drawing finder: exact customer part, latest revision only, related documents, each with link and revision
MVP
Wrong-revision mistakes
Review summary: one page per change for engineering, quality and planning
MVP
Repeated research (cause c)
Draft the full ECR / ECN document
Later
Once summaries are trusted
Routing and reminders between departments
Later
Queue delays (cause a)
Suggest related products
Later
Sales upside
6. Non-functional requirements
Requirement
Target
Accuracy
Correct part at its latest revision in the top 3 results for 98% of requests
Traceability
Every fact in an output cites its source document and revision
Human review
100% of outputs reviewed by an engineer; no automatic sending
Latency
Full result within 30 seconds (today the process takes hours to days)
Cost
Under $0.10 per request
Data privacy
Public demo: synthetic data and a hosted LLM API. Production: confidential and government parts need a model hosted inside the company, with access control by role
7. Success metrics
Metric
Today
Target
How to measure
ECN cycle time
About 1 week
About 3 days
Dates in the ECN system, before vs after
ECNs sent back for missing information
Unknown (assumption: frequent)
Down by half
Count of ECNs reopened for customer questions
Wrong-revision mistakes
Occasional
0
Quality incident log
Drawing-finder accuracy
n/a
98% top 3
Offline eval set of labelled requests
Summaries accepted with minor edits
n/a
80% (assumption)
Engineer rating on each summary
8. Risks and mitigations
Risk
Mitigation
Copilot shows an older drawing revision
Filter to released, latest revisions only; always display revision number and date
LLM invents a part or a value
Answer only from retrieved documents, cite every source, say "not found" instead of guessing
CAD files are not readable as text
Index drawing PDFs, title-block metadata and documents, not native SolidWorks files
Engineers don't trust it
Human review on every output, visible sources, start with one engineering team
Confidential data leaves the company
Production uses an in-house model and role-based access; the public demo uses synthetic data only
9. Open questions
• How many ECRs and ECNs per week? (Sets the business case and load.)
• Where are drawings stored, and can PDFs with revision metadata be exported?
• Which fields must an ECR contain? (Defines the intake checklist.)
• What share of ECNs bounce back today? (The baseline for the second metric.)