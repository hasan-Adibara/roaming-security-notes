# Roaming security: prevention is negotiation, detection is defense

Roaming is the oldest federation in telecom: when a foreign subscriber camps on your network, your elements serve them based on signaling exchanged with a home network you have never audited, through IPX intermediaries you may not be able to name. My thesis from years of interconnect and roaming assessment inside an operator: the security posture of your network, for visiting subscribers, is the minimum of your own controls and every home network's controls, forwarded through every hub in the path. There is no compensating control for a well-formed message from a trusted peer -- the protocols were designed on the assumption that club membership equals authorization. Everything in roaming security is about building policy where the protocol has none, and about knowing precisely who is inside the club for each message type.

## Home-routed S8 and the exposure that refuses to die

Home-routed roaming -- the dominant model -- sends the visiting subscriber's traffic home over the S8 interface: GTP-C for session control between your SGW and the partner's PGW, GTP-U for the user plane. The consequence is structural: your access network carries encrypted tunnels you cannot inspect, terminated on equipment in a foreign jurisdiction, with charging and policy decided by the partner. For the visited operator, S8 is an inbound interface where well-formed GTP-C messages from home networks create, modify, and tear down bearers; the classic GTP abuse families -- bearer manipulation, spoofed Create Session requests, charging bypass via crafted contexts -- all become reachable from every partner's core. For the home operator the risk runs the other way: your subscriber's traffic transits IPX hops you do not control, and lawful intercept, QoS, and even data-plane availability depend on partners' discipline. The consequence that follows: in home-routed roaming, neither side fully controls the subscriber's path, so neither side's security architecture describes the subscriber's actual exposure. Assessments must test S8 from the partner's perspective -- what will your SGW accept, and from whom:

```
# S8 acceptance test (test APN + test IMSI range, agreed window)
# probe: Create Session Request from a partner-simulated GTP-C peer
gtp_echo -peer <partner-pgw-ip>            # liveness first
# then the real question: does the SGW validate F-TEID, IMSI/MSISDN
# pairing, and PLMN scope -- or accept anything well-formed?
```

## The IPX layer -- a hop you pay for, trust, and cannot audit

Between visited and home networks sit IPX providers -- the GRX evolution carriers offering signaling and data transit plus services like Diameter Edge Agent functions, SMS hubs, and signaling firewalls-as-a-service. The IPX is simultaneously a control point and a trust liability: a DEA at the IPX can enforce IR.88-derived filtering on your behalf, and the same IPX terminates TLS or IPsec for every leg, meaning every message is plaintext inside the hub. The question that matters in assessment is not "do we use an IPX" but "what exactly does our IPX enforce, attested by whom, and what is our own edge doing independently." I have assessed operators whose entire signaling policy was outsourced to a hub's standard template -- when I asked to see the rule set applicable to their own PLMN, nobody in the room had it. Defense in depth here is not a slogan: your DEA and firewall must apply your own policy at your own edge, treat the IPX as transit rather than as a trust anchor, and monitor from the assumption that any IPX employee or compromise is inside your signaling perimeter. The layered-policy model I score against:

| Layer | Who enforces | What to verify | Failure symptom |
|---|---|---|---|
| IPX DEA | hub's template | rule export for YOUR PLMN, attestation | silent answering of restricted ops |
| Own DEA/firewall | your security team | per-peer policy matches IR.88 scope | template drift after vendor changes |
| Element ACLs | operations | signaling elements accept edge sources only | direct peer reachability to HSS |
| Monitoring | detection | per-peer operation baselines + alerts | abuse discovered by partner, not you |

## Partner assurance is continuous, evidence-based, and mostly absent

Roaming assurance in most operators is a compliance department exchanging questionnaires at onboarding and never again. That model fails because networks change: a partner's firewall rules are re-templated, a new hub is added to their path, an element gets misconfigured during an upgrade -- and none of that appears in a questionnaire. What works is continuous testing: authorized signaling tests from partner-PLMN vantage points on a schedule, checking what your network answers to the restricted Category 1 operations (location queries, routing info, subscriber data requests) per IR.88's intent; monitoring analytics that profile per-peer message patterns and alert on operations a partner has no business originating; and an incident path with partners and hubs that is exercised before the incident. The economics run the same direction: roaming fraud -- from interconnect bypass to fake-location and SMS abuse -- monetizes through exactly the policy gaps these tests find, and each gap is exploitable at scale across your entire subscriber base simultaneously. GSMA's FS.11 (SS7), FS.32 (Diameter), and IR.88 (LTE roaming) give you shared vocabulary with partners; use it, because a finding framed in GSMA terms gets fixed in weeks and one framed ad hoc gets debated for quarters.

## Diameter roaming specifics and the S6a perimeter

LTE roaming adds a specific perimeter problem: your MME speaks S6a Diameter to foreign HSS networks via IPX DEA, and your own HSS answers Diameter from visiting networks' MMEs. The operations that matter -- Authentication-Information and Update-Location -- are precisely the high-value ones: authentication vectors are the raw material for subscriber impersonation, and Update-Location is the primitive behind location tracking and redirection research. The checklist I actually run: enumerate every peer relationship (direct and via hub); verify per-peer policy matches IR.88 scope; test whether restricted operations are refused or silently answered; check whether origin validation exists beyond the adjacent hop; and confirm the edge decrypts-and-filters rather than passing encapsulated traffic through. The recurring finding is silent answering: the network processes a request a visiting network should never have made, no alarm fires, and the only evidence is in signaling logs nobody reads. That is a detection gap, not a policy gap -- the policy existed on paper, and nothing observed its enforcement. The baseline query that surfaces silent answering is simple and worth running before any tooling purchase:

```
# silent-answering hunt, per restricted operation (Diameter S6a)
tshark -r dea-capture.pcap -Y 'diam.cmd.code==318' \
  -T fields -e diam.originHost -e diam.userName -e frame.time \
  | sort -u
# any origin-host outside the approved visiting-MME list that received
# an answer (not a DIAMETER_UNABLE_TO_COMPLY result) is the finding
``` The defender telemetry that closes it: per-peer, per-operation counters with baselines; hard alerts on foreign-origin Update-Location for your subscribers outside active roaming agreements; monitoring of Authentication-Information request volume per visiting network (vector-harvesting shows up as volume); and a monthly reconciliation of the peer table against actual observed origin-realms, because peers appear in signaling traffic before they appear in documentation.

## Commercial levers nobody pulls

Roaming security improves faster through commercial channels than through technical persuasion, and most security teams never use those channels. Roaming agreements are renegotiated periodically; IR.88-derived security annexes, test-evidence requirements, and incident-notification clauses belong in those negotiations, and a security team that supplies ready-made language gets it included. The GSMA gives further commercial weight: interconnect abuse affecting your subscribers can be escalated through industry channels, and hubs compete commercially on security services -- a documented, evidence-based complaint about policy gaps is a commercial event, not just a technical one. Inside the operator, the sponsorship that matters is executive: signaling security needs a named owner who can arbitrate between operations convenience and policy strictness, because every firewall rule I have seen weakened was weakened by operations for a legitimate-sounding reason and nobody was empowered to say no. One commercial conversation still amuses me: after a partner briefing where I presented raw tshark evidence, the partner's roaming manager asked why we were "still doing packets" when they had passed an audit. The audit did not ask what their network answered to our subscribers; the packets did. The most effective artifact I ever delivered was not the findings list but a one-page "what our network answered, per partner, per restricted operation" matrix from monitoring data -- partner managers could take it directly into commercial meetings, and two of the gaps it showed were closed by the partners within a month, without a single technical argument. The wider lesson: roaming security is a governance product as much as an engineering one, and the organizations that improve are the ones where the security team learned to speak in roaming-agreement and revenue-protection terms.

The line I will put my name on: in roaming, prevention is negotiation and detection is defense -- you will never block every abusive message at the edge, so invest equally in knowing, per peer and per operation, exactly what your network answered and why.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
