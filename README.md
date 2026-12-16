# Roaming security: prevention is negotiation, detection is defense

Roaming is the oldest federation in telecom: a foreign subscriber camps on your network and your elements serve them based on signaling exchanged with a home network you never audited, through IPX intermediaries you may not be able to name. My thesis from years of roaming assessment: for visiting subscribers, your network's posture is the minimum of your controls and every home network's controls, forwarded through every hub in the path. There is no compensating control for a well-formed message from a trusted peer -- the protocols assume club membership equals authorization. Roaming security is building policy where the protocol has none, and knowing who is in the club per message type.

## Home-routed S8 and the exposure that refuses to die

Home-routed roaming -- the dominant model -- sends the visiting subscriber's traffic home over S8: GTP-C for session control between your SGW and the partner's PGW, GTP-U for user plane. The consequence is structural: your access network carries encrypted tunnels you cannot inspect, terminated in a foreign jurisdiction, with charging and policy decided by the partner. For the visited operator, S8 is an inbound interface where well-formed GTP-C messages from home networks create, modify, and tear down bearers; the classic abuse families -- bearer manipulation, spoofed Create Session requests, charging bypass -- become reachable from every partner's core. For the home operator the risk runs the other way: subscriber traffic transits IPX hops you do not control, and lawful intercept, QoS, and data-plane availability depend on partners' discipline. The consequence: in home-routed roaming neither side controls the subscriber's path, so neither side's security architecture describes the subscriber's exposure. Assessments must test S8 from the partner's perspective -- what will your SGW accept, from whom:

```
# S8 acceptance test (test APN + test IMSI range, agreed window)
# probe: Create Session Request from a partner-simulated GTP-C peer
gtp_echo -peer <partner-pgw-ip>            # liveness first
# then the real question: does the SGW validate F-TEID, IMSI/MSISDN
# pairing, and PLMN scope -- or accept anything well-formed?
```

## The min() operator: a mental model for federation security

The frame I use to organize roaming exposure is **the min() operator**: in a federation, your security floor is the minimum of everyone in the chain, and no amount of excellence above the minimum buys anything -- the attacker only needs the weakest participant, once. The model's arithmetic is what makes it bite. An operator with two hundred roaming agreements, each partner itself roaming through hubs with their own partner sets, sits at the bottom of a transitive closure of several hundred networks; if even five percent of those have signaling firewalls running permissive vendor templates, ten-plus networks in your effective trust set will answer Category 1 questions they should refuse -- and from your subscribers' point of view, ten is the number that matters, not the ninety-five percent compliance rate. The model also explains why roaming incidents feel structurally unfair: your network answered correctly according to the protocol's club model, the originating network was negligent, and the subscriber's bank account was drained anyway -- min() is not a blame allocation, it is a floor computation, and floors do not care whose fault the minimum is. The operational consequences follow directly. Since you cannot raise the partners' floor by decree, your controls split into what you can enforce (your own edge policy, per-peer monitoring, element ACLs) and what you can only influence (partner discipline, hub filtering), and the second category is where most operators spend nothing -- which is why commercial levers, covered later, are a security control and not a relationship nicety. And since the floor moves whenever any partner changes anything, the minimum is a live value, recomputed every time a partner re-templates a firewall, and the only instrument that tracks it is your own per-peer telemetry.

## The IPX layer -- a hop you pay for, trust, and cannot audit

Between visited and home networks sit IPX providers -- the GRX evolution carriers offering signaling and data transit plus DEA functions, SMS hubs, and firewalls-as-a-service. The IPX is control point and trust liability at once: a DEA at the IPX can enforce IR.88-derived filtering for you, and the same IPX terminates TLS or IPsec on every leg, so every message is plaintext inside the hub. The question that matters is not "do we use an IPX" but "what exactly does our IPX enforce, attested by whom, and what does our own edge do independently." I have assessed operators whose entire signaling policy was outsourced to a hub's standard template -- asked to see the rule set for their own PLMN, nobody in the room had it. Defense in depth here is not a slogan: your DEA and firewall apply your own policy at your own edge, the IPX is transit rather than trust anchor, and monitoring assumes any IPX compromise is inside your signaling perimeter. The layered-policy model I score against:

| Layer | Who enforces | What to verify | Failure symptom |
|---|---|---|---|
| IPX DEA | hub's template | rule export for YOUR PLMN, attestation | silent answering of restricted ops |
| Own DEA/firewall | your security team | per-peer policy matches IR.88 scope | template drift after vendor changes |
| Element ACLs | operations | signaling elements accept edge sources only | direct peer reachability to HSS |
| Monitoring | detection | per-peer operation baselines + alerts | abuse discovered by partner, not you |

## Partner assurance is continuous, evidence-based, and mostly absent

Roaming assurance in most operators is a compliance department exchanging questionnaires at onboarding and never again. The model fails because networks change: rules get re-templated, a new hub joins the path, an element is misconfigured in an upgrade -- none of it appears in a questionnaire. What works is continuous testing: authorized signaling tests from partner-PLMN vantage points on a schedule, checking what your network answers to the restricted Category 1 operations (location queries, routing info, subscriber data requests) per IR.88's intent; analytics that profile per-peer message patterns and alert on operations a partner has no business originating; and an incident path with partners and hubs exercised before the incident. The economics run the same direction: roaming fraud -- interconnect bypass, fake-location, SMS abuse -- monetizes through exactly the gaps these tests find, each exploitable at scale across the entire subscriber base at once. GSMA's FS.11 (SS7), FS.32 (Diameter), and IR.88 (LTE roaming) give shared vocabulary with partners; use it -- a finding framed in GSMA terms gets fixed in weeks, one framed ad hoc gets debated for quarters.

## The judgment calls: what to test, whom to pressure, and when

The decision tree starts at assurance design, and the first fork determines whether you ever see your real floor. **Fork one: assurance by questionnaire or by probe?** The tempting move is the questionnaire -- cheap, scalable, diplomatically safe, and it produces a compliance artifact for the audit file. Wrong turn: a questionnaire measures what the partner believed at onboarding, in the format their own compliance department optimizes for, and it has never once in my experience caught a template drift, a rogue hub path, or a silently answered restricted operation -- the three things that actually define your floor. The right move is scheduled probing from partner vantage points plus monitoring baselines, with the questionnaire demoted to the onboarding artifact it is. **Fork two: a probe shows a trusted partner answering restricted operations.** The tempting move is the technical escalation -- block the peer at your edge immediately. Wrong turn twice over: blocking a live roaming partner affects thousands of real subscribers, and the partner's fix latency is governed by the commercial relationship, not your ticket priority. The right path runs evidence first (captured traces, framed in IR.88 language), then the incident path with the partner and hub, then edge filtering scoped to the operation -- not the partner -- if the window demands it. **Fork three: the IPX offers firewalls-as-a-service and the capex argument is strong.** The tempting move is to accept and retire your own edge device. Wrong turn: a hub-enforced policy is a policy you cannot read, diff, or prove -- and when the regulator asks what your network answered and why, "the vendor's template" is not an answer anyone has ever accepted. The right move is layered: accept the hub's filtering as one layer, keep your own policy at your own edge, and verify both from the wire on a schedule.

## Diameter roaming specifics and the S6a perimeter

LTE roaming adds a specific perimeter problem: your MME speaks S6a Diameter to foreign HSS networks via IPX DEA, and your own HSS answers Diameter from visiting networks' MMEs. The operations that matter -- Authentication-Information and Update-Location -- are precisely the high-value ones: authentication vectors are the raw material for subscriber impersonation, and Update-Location is the primitive behind location tracking and redirection research. The checklist I actually run: enumerate every peer relationship (direct and via hub); verify per-peer policy matches IR.88 scope; test whether restricted operations are refused or silently answered; check whether origin validation exists beyond the adjacent hop; and confirm the edge decrypts-and-filters rather than passing encapsulated traffic through. The recurring finding is silent answering: the network processes a request a visiting network should never have made, no alarm fires, and the only evidence is in signaling logs nobody reads. That is a detection gap, not a policy gap -- the policy existed on paper, and nothing observed its enforcement. The baseline query that surfaces silent answering is simple and worth running before any tooling purchase:

```
# silent-answering hunt, per restricted operation (Diameter S6a)
tshark -r dea-capture.pcap -Y 'diam.cmd.code==318' \
  -T fields -e diam.originHost -e diam.userName -e frame.time \
  | sort -u
# any origin-host outside the approved visiting-MME list that received
# an answer (not a DIAMETER_UNABLE_TO_COMPLY result) is the finding
```

The defender telemetry that closes it: per-peer, per-operation counters with baselines; hard alerts on foreign-origin Update-Location outside active agreements; Authentication-Information volume per visiting network (vector-harvesting shows as volume); and a monthly peer-table reconciliation against observed origin-realms -- peers appear in signaling traffic before documentation.

## Commercial levers nobody pulls

Roaming security improves faster through commercial channels than through technical persuasion, and most security teams never use those channels. Roaming agreements are renegotiated periodically; IR.88-derived security annexes, test-evidence requirements, and incident-notification clauses belong in those negotiations, and a security team that supplies ready-made language gets it included. The GSMA gives further commercial weight: interconnect abuse affecting your subscribers can be escalated through industry channels, and hubs compete commercially on security services -- a documented, evidence-based complaint about policy gaps is a commercial event, not just a technical one. Inside the operator, the sponsorship that matters is executive: signaling security needs a named owner who can arbitrate between operations convenience and policy strictness, because every firewall rule I have seen weakened was weakened by operations for a legitimate-sounding reason and nobody was empowered to say no. One commercial conversation still amuses me: after a partner briefing where I presented raw tshark evidence, the partner's roaming manager asked why we were "still doing packets" when they had passed an audit. The audit did not ask what their network answered to our subscribers; the packets did. The most effective artifact I ever delivered was not the findings list but a one-page "what our network answered, per partner, per restricted operation" matrix from monitoring data -- partner managers could take it directly into commercial meetings, and two of the gaps it showed were closed by the partners within a month, without a single technical argument. The wider lesson: roaming security is a governance product as much as an engineering one, and the organizations that improve are the ones where the security team learned to speak in roaming-agreement and revenue-protection terms.

## Where roaming controls fail, and the recovery that keeps partners talking

Failure in roaming security has a diplomatic dimension the rest of security lacks, and the wrong recovery costs more than the finding. **The silent-answering hunt returns an origin-host you cannot map to any agreement.** You notice in the first query's output. Wrong recovery: block the origin at the edge while investigating. Right recovery: capture first, correlate against the peer table and the hub's records -- in a chain with multiple transit hops, the unmapped origin is usually a hub-side path nobody documented, and blocking it blind takes down a partner's live subscribers for a documentation gap. **A partner disputes your trace evidence.** Wrong recovery: re-run bigger tests to overwhelm them. Right recovery: deliver the per-partner, per-operation answer matrix from monitoring -- the artifact that shows a pattern rather than an incident, because a single trace is arguable and a quarter of baselined behavior is not; that matrix closed two partner gaps in a month in my own record without one technical argument. **Your own monitoring flags a partner pattern that looks like location tracking.** Wrong recovery: confront the partner's engineering team directly. Right recovery: route through the agreed incident path and the GSMA escalation channel -- the confrontation that bypasses governance converts a solvable finding into a diplomatic incident, and you will need that relationship for the next finding. **Operations weakens an edge rule "temporarily" for a launch.** Wrong recovery: re-litigate in the ticket. Right recovery: the named executive owner arbitrates, per the governance decision made before the pressure existed -- because the temporary rule is how every permissive default I have ever found was born, and the arbitration has to be cheaper than the exception. The meta-rule across all four: in a federation, evidence travels and relationships persist, so every recovery should produce a better record and a workable partner channel -- the technical fix without either one is next quarter's finding.

The line I will put my name on: in roaming, prevention is negotiation and detection is defense -- you will never block every abusive message at the edge, so invest equally in knowing, per peer and operation, what your network answered and why.

## Steel-manning the defense: the strongest roaming defense is a real signaling firewall estate -- and its blind spot is the peer's copy

Your signaling firewall enforces your policy on your borders, and that is where its authority ends: every attack here that worked did so through a peer whose own filtering was weaker, misconfigured, or absent. The attacker does not attack the strong firewall; they enter through the weakest network that still has a roaming agreement with your partners -- the Diameter routing cloud happily delivers their forged Update-Location from there. So the control is not your firewall, it is your partners' firewalls -- which you do not own and can only influence through the commercial lever (contract, price, delisting) that most operators never pull. Can you verify a peer's posture? Only with evidence: test traffic under the agreements' testing clauses produces per-partner measurements that turn "we assume our partners filter" into a scored table. The dialectic's hard edge: if a partner refuses testing, that refusal is itself the finding, and the commercial question answers itself. The defenders who escape the loop treat partner assurance as continuous measurement plus contract enforcement, not an annual questionnaire everyone grades themselves on.

## The whole path once: one Diameter Update-Location from forged origin to silent answer

Follow the attack and the missed signals together. (1) Entry -- the adversary has a foothold on a GRX-connected element through a weak-filtering peer; the forged Update-Location carries a legitimate Realm and a spoofed origin host matching that peer's documented naming. (2) Arrival -- the home network's Diameter front-end receives it; the host name is not in the peer's registered host list, but that check is on the optional-verification list this quarter. (3) Answer -- the HSS answers with subscriber data; the response routes back through the same permissive path. (4) The silence -- no alert fires anywhere, because volume looks normal for a busy roaming day and the anomaly is per-message, not aggregate. (5) Detection after the fact -- a partner-assurance replay of the same forged origin (authorized, test window) reproduces the answer, converting hypothetical to evidenced and naming the responsible hop. (6) Remediation -- the mandatory-verification check flips on, the test re-runs monthly, and the partner's score enters commercial review. The lesson: the attack succeeded on a check that existed but was not mandatory, and was found only because someone ran the replay.

## Actor tiers on the same weakness

A research team discovers the weakness and publishes; operators read it, agree it applies, and change nothing for two years -- the paper tier's impact is real but latent. Criminal groups with GRX access monetize location and SMS interception directly, and their footprint is the rented element in a weak-peer country; attribution lands on the peer. A state-tier adversary values the same access for tracking and coercion, and their patience means they touch subscribers rarely enough to never trip a volume anomaly -- only the integrity check catches them, which is why making it mandatory is the difference between compliance and protection.

## Detection artifact: foreign-origin Update-Location volume baseline

```text
# detection_rule: foreign-origin Update-Location baseline
# intent: detect forged-origin location queries the filters let through
DATA:      Diameter S6a/S8 Update-Location records, per visited network
WINDOW:    30-day per-partner baseline (volume, per-IMSI frequency, hour-of-day)
MODEL-A:   partner volume outside 4 sigma of baseline -> P3 (bulk anomaly)
MODEL-B:   IMSI queried by a partner with no current subscriber relationship
           -> P1 (impossible roaming; forged or stale routing data)
MODEL-C:   origin host not in the partner's registered host list -> P1
           (make this check mandatory, not best-effort)
SUPPRESS:  documented test windows with ticket IDs; MME pool changes with CMDB
HUNT:      monthly replay of forged-origin test cases per partner; score
```



## What I would hunt next

Two threads. First: per-partner integrity scoring as a published index -- aggregating replay results across the industry (anonymized) creates the market pressure questionnaires never have, because nobody wants to be the bottom decile on a public board. Both are data-sharing problems wearing engineering costumes, the honest description of most roaming security work.

## Proof of concept

v5-poc/roaming-security-notes-poc.py is the foreign-origin hunt in stdlib: it reads a synthetic S6a log, splits Update-Location traffic into approved visiting-MME peers and unknown origin hosts, baselines the peers, flags strangers. The core:

```python
if cmd != "Update-Location":
    continue
if origin in APPROVED:
    peers[origin] += 1
else:
    strangers[origin] += 1
```

Expected output: `[peer ]` lines per approved MME with UL counts against the baseline band, a `[flag ]` line for `ims-fraud-01.ipx.example` -- eight Update-Location requests in ten minutes from an origin host that never answered before -- and a `[verdict]` opening the silent-answer hunt. The fixture encodes the min() federation model: the attacker needs to be only one acceptable-looking peer, and the baseline is the only thing that notices.

## The lab

v5-lab/roaming-security-notes-lab.yml runs the hunt in a stock python container against the fixture. No live signaling: the same adjudication runs unchanged against an authorized export of real Diameter logs -- the detection is log-reading, not an appliance.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.

## Taking it further

### At fleet size
Home-routed versus local-breakout analysis is the known frame; the senior surface is *the partner estate as attack surface* — the IPX connectivity graph, the per-partner filtering differences, and the contractual security clauses (GSMA MA5.2 and friends) that nobody validates technically. At scale the senior question is: which roaming partner's compromise is this network's compromise, and what does the answer cost.

### The advanced variant
Three lines past the S8 analysis: *per-partner validation* (the filtering that the newest partner's setup engineer actually deployed versus the contract's schedule — test or verify each interconnect independently, because they diverge), *the IoT/roaming-SIM estate* (the MVNOs and eSIM fleets that roam into your network with credentials your fraud systems treat as trusted — their compromise is your problem), and *the breakout decision review* (local breakout reduces latency and multiplies the exposure surface — audit each breakout decision against the visited network's actual security posture, which you cannot see, which is the point). The advanced output feeds both security and commercial teams.

### The neighboring repos
The interconnect filtering economics is `ss7-diameter-security-notes`; the core segmentation that receives roaming traffic is `telecom-core-segmentation`; the subscriber-identity trust frame is `lte-security-assessment`.
